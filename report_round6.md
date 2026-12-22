# Round 6 — Frontier theorems after the collapse and economics study

**Status labels:** proved, independently reproduced, numerically supported, conjectural, refuted.

## 1. Summary

Rounds 3–5 used **free-clock/layer-specific** replacement schedules. Round 6 attacked the remaining theoretical gaps and produced sharper positive and negative results:

- Time-invariant realization can require strictly more bits than the free-clock quotient, with an **unbounded additive gap** of \(\lceil\log_2 T\rceil\) bits and an exact characterization of when there is no gap.
- The total-observation lower-bound equality chain survives exactly, but **partial observation/don't-care and feedback split it** into a strict hierarchy with minimal witnesses.
- On unary machines exact prediction is cheap and proved; on arbitrary binary machines exact prediction needs linear queries/one-way communication bits.
- General port-partition theorems settle unlimited rebundling: cut/log-rank minimizes to a simple bound and CP/tensor rank does not collapse (GHZ vs W).
- Additive/linear CA families have proved polynomial-size shift-DAG representations and exact query costs, while general SLP query evaluation has exact depth/lookup tradeoffs.
- Library compilation is weakly NP-hard (knapsack) and strongly hard in the general caching model; cascade error is characterized by an exact amplification constant; causal-state count and minimal stochastic-generator size can diverge **without bound** (2-state generator vs \(q\) causal states and \(C_\mu=\log_2 q\), \(q\ge2\)).

All ten lanes completed and were independently audited. Integrated suite: **748 tests pass**, Lean builds unchanged, and manifests verify.

## 2. Time-invariant vs free-clock/layer-specific realization

Lane 1 proved: for free-clock maximum residual count \(q=\max_t q_t\) and time-invariant minimum state count \(N_T\),
\[
q \le N_T \le \min(|Reach_R^{\le T}|,\ \sum_{t<T} q_t) \le Tq,
\]
hence
\[
b_{\mathrm{free}}\le b_{\mathrm{stat}}\le b_{\mathrm{free}}+\lceil\log_2 T\rceil.
\]
Both state and bit bounds are tight. At \(T=1\), \(N_1=q_0\) and no gap exists. Bit-optimality only requires \(N_T\le2^{b_{\mathrm{free}}}\), not \(N_T=q\).

- **Exact state-optimality characterization:** \(N_T=q\) iff a maximum-width layer admits a compatible situation-level labelling (max-layer situation congruence); non-max layers can split one residual class across blocks.
- **Minimal counterexamples:** `toggle_two_phase` (2 states, one input, \(T=2\)) gives \(b_{\mathrm{free}}=0\), \(b_{\mathrm{stat}}=1\); `branch_hidden_phase` and `single_input_three_state_witness` give 1 vs 2 bits. Minimality is supported by \(T=1\) no-gap and bounded enumeration of smaller labeled machines.
- **Tight unbounded family:** `chain_family(T)` has \(q=1\), \(N_T=T\), \(b_{\mathrm{free}}=0\), \(b_{\mathrm{stat}}=\lceil\log_2 T\rceil\). Thus the free-clock collapse of Rounds 3–5 is genuinely special; a time-invariant program pays an additive log-horizon penalty in the worst case. Reduced OBDD width and total node count are not equal to the time-invariant count.

## 3. Partial observation and feedback split the lower-bound chain

Lane 2 showed:

- **Total-observed open loop:** the Round-5 equality chain survives exactly (2,592 bounded equality checks, 0 failures): arbitrary-replacement bits = contextual quotient bits = one-way deterministic communication = reduced time-ordered OBDD width = streaming memory.
- **Partial observation / free don't-care:** the chain splits:
  \[
  D_{\mathrm{ow}}\le C_{\mathrm{arb}}\le Q_{\mathrm{lit}},
  \]
  where literal partial-OBDD width equals \(Q_{\mathrm{lit}}\), while completion OBDD width and streaming completion memory equal \(C_{\mathrm{arb}}\). Minimal witnesses: P-W1 (2 states, \(T=1\)): \(Q_{\mathrm{lit}}=1\) bit vs \(D_{\mathrm{ow}}=C_{\mathrm{arb}}=0\); P-W2 (4 initial states, \(T=2\)): strict \(D_{\mathrm{ow}}=1<C_{\mathrm{arb}}=2<Q_{\mathrm{lit}}=3\) bits.
- **Output feedback:** with declared coupled semantics, coupled and prescribed behavior coincide under full raw observation (78,848 replacement checks, 0 mismatches); \(D_{\mathrm{fb}}\le C_{\mathrm{arb}}^{\mathrm{fb}}\); open-loop cost upper-bounds feedback cost. Witnesses: FB-W1 partial unobserved raw output gives prescribed/static 0 < coupled 1 bit; FB-W2 feedback restriction lowers open-loop chain 1→0 bits; FB-W3 literal path index 1 bit > coupled/one-way/open-loop quotient 0.
- Independent audit: minimal DC separations 0<1 and 1<2 bits; full-observation feedback trace restriction gives 0 vs 1 bit despite full per-time alphabet; hidden-output steering has 4/16 valid one-state prescribed candidates vs 0/16 coupled-valid.

Thus no single lower bound captures partial/feedback contextual cost; the model/observation/feedback semantics must be declared.

## 4. Compact prediction: positive theorem and lower bounds

Lane 3 proved a genuine cheap exact predictor for **unary contexts** (single active input, singleton initial state, total observation): the observed stream's minimal preperiod/period \((p,q)\) gives \(C_{\mathrm{arb}}\) states \(=p+q\), using a summary of \(2\lceil\log_2(n+1)\rceil\) bits and at most \(2n\) table-entry queries. For \(|A|=1\), \(C_{\mathrm{quot}}=p_{\mathrm{raw}}+q_{\mathrm{raw}}\); injective observation gives equality.

On arbitrary binary full-observation machines, exact prediction is expensive:

- Every predictor of \(C_{\mathrm{arb}}\) or \(C_{\mathrm{quot}}\) on \(n\)-state machines needs at least \(n\) single-entry queries (chain family); exact minimax values \(Q_{\mathrm{full}}(2)=6\), \(Q_{\mathrm{unary}}(2)=3\), \(Q_{\mathrm{unary}}(3)=6\).
- On an INDEX family with \(n=k+1\), exact prediction requires exactly \(k=n-1\) one-way communication bits (all \(2^k\) rows distinct); Bob→Alice direction is only \(O(\log k)\).
- Without DC, exact cost is polynomial via partition refinement; with free DC it inherits NP-hardness from the graph-coloring closed-cover reduction.
- Counterexamples show free-DC unary boundary (`p+q=2` vs \(C_{\mathrm{arb}}=1\) state/0 bits vs \(C_{\mathrm{quot}}=2\) states), coarse total observation with hidden inputs, and affine nonzero-initial machines. Independent audit found `D_7` vs `T_7` with identical size/reachable counts/depth-5 trees for all seven states but \(C_{\mathrm{arb}}=7\) vs 6.

## 5. General port-partition and rebundling theorems

Lane 4 proved for any tensor on \(n\ge k\ge2\) ports with local dimensions \(\le d\):
\[
\min_{\pi}\max_{B\in\pi}\log_2\operatorname{rank}(T_{B|B^c})\le m(n,k)\log_2 d,\qquad
m(n,k)=\min(\lceil n/k\rceil,k-1).
\]
Generic full-cut tensors attain equality; sum-of-log-ranks bound \(\min(n,2(k-1))\) is also tight generically. Singleton peeling explains the bound.

For CP/tensor rank, universal qubit upper bound \(C_{\mathrm{CP}}\le2^{2k-3}\), generic lower bound \(2^{m(n,k)}\). **Cut function does not determine CP rank:** GHZ\(_n\) and W\(_n\) have identical complete cut functions (all cuts rank 2), yet \(C_{\mathrm{CP}}(\mathrm{GHZ}_n;k)=2\) while \(C_{\mathrm{CP}}(\mathrm W_n;k)=k\), giving strict non-collapse for every \(k\ge3\). Exact exhaustive checks cover all 256 3-qubit and all 65,536 4-qubit GF(2) tensors at \(k=2,3,4\); a rational mask 5804 has maximal four-qubit cuts and forces CP lower bound ≥4 at \(k=3\); over GF(2) at \(n=4,k=3\) exact max `cut_min` is 3, so finite-field tightness can fail. Bell-product graph tensors have cut rank \(2^{|\delta_G(S)|}\), and prescribed block sizes reduce to balanced \(k\)-partition/minimum bisection (NP-hard).

Independent audit confirmed GHZ3 vs W3, GHZ4 vs W4 (all cut ranks 2, CP ranks 2 vs 4), and no 4-qubit tensor with all three 2|2 cuts full rank. Explicit non-dihedral port permutations collapse Rules 90/102 for odd \(t=1,3,5\); dihedral frames are absent at \(t=3,5\), so the prior t=3 1.193-bit dihedral gap is a port artifact.

## 6. Linear-CA grammar compression and query bounds

Lane 5 proved the Frobenius/dyadic product structure of additive CA and a polynomial-size shift-XOR dyadic DAG: \(1+k(m+1)\) nodes, \(O(k^2)\) bits for fixed additive rules. For Rule 90, exact \(1+3k\) nodes, \(3^k\) nonzero cells, unfolded tree \((5\cdot3^k-3)/2\); row program has \(1+3\,\mathrm{popcount}(t)\) nodes and \(2^{\mathrm{popcount}(t)}\) support, with Lucas/submask cell formula and DAG path-query cost. Exact ratios: dyadic \(D_8\) program 590 bits vs dense table 130,838; \(D_{16}\) 1,752 vs 8,589,869,094 bits; row \(R_{65535}\) 1,096 vs 131,093 bits. First dense-table win at \(k=4\); row-program first win at \(t=255\). 40,221 exact checks passed. Independent audit verified all 8 additive rules, found Rule 90 on \(w=8\) has \(F^8=0\) and Rule 150 has \(F^8=I\).

Lane 6 proved exact grammar-query bounds:

- 1D/2D binary-concatenation SLP with \(g\) nodes expands to at most \(2^{g-1}\); point/cell query inspects at most \(g\) nodes, and the self-concatenation chain needs exactly \(g\) inspections. In the online pointer-inspection model this is an \(\Omega(g)\) per-query lower bound; a dense census costs \(gA\) visits vs \(O(g+A)\) expansion.
- Finite-state compressed evaluation: bottom-up transition composition takes exactly \(g s\) table lookups and at most \(g s\lceil\log_2 s\rceil\) bits; memoized single-start evaluation uses at most \(g s\) pairs; streaming uses \(N\) steps and \(\lceil\log_2 s\rceil\) bits. Full-map time wins iff \(g s<N\) (parity first wins at \(k=3\), mod-3 at \(k=4\); \(s=64\) wins where \(s=128\) loses at \(N=1024,g=12\)).
- Time-ordered ROBDD width \(W_v\le r_v\le s\) residual classes; mod-5 witnesses \(r_v=s=5\) and strict \(W_v<r_v\).
- CA query from SLP-compressed initial row: exact rule evaluations \(\sum_{r=0}^{t-1}\min(N,2r+1)\) and \(\min(N,2t+1)\) base SLP queries.

Independent audit notes naive SLP equality cost \(N\log N>N\) is an algorithm artifact, not a representation lower bound.

## 7. Library hardness, approximate cascade, causal-state/generator separation

**Library complexity (lane 7):** static subset compilation is exactly 0/1 knapsack (weakly NP-hard, pseudo-poly DP, FPTAS); explicit CA catalog selection is polynomial because rule-parameter bits make effective capacity \(O(\text{input})\). Dynamic offline cache has an exact interval-selection characterization and a knapsack-to-cache reduction; general caching is strongly hard (Folwarczný–Sgall cited). Set cover coverage-extension reduction verified on 98 families; multi-host decomposes to per-host knapsacks when the compiled set is fixed. Exact small checks (5,103 static, 2,520 interval, 5,508 cache-knapsack, 315 H=1, 24 H=2) had 0 mismatches. Independent audit notes independent subset selection is knapsack, not strong set-cover hard; partial-library witness 638<640<652 holds only under declared runtime weight.

**Approximate cascade (lane 8):** proved exact single-symbol amplification constant bound \(d_H(Z,Z')\le A_T(M)d_H(Y,Y')+e_2(Y')\), tight at upstream error 1. Memoryless downstream contractions are exact in all four error regimes; a stateful approximate-downstream witness has true-law downstream error 0 but cascade worst-trace/EH error \(T-1\) starting at \(T=3\). TV obeys data-processing, separating it from EH/worst trace; rare-event pulse/latch has same upstream vector but TV preserved while WT/EH grow. Bounded input-memory bound \(A_T\le\min(T,m+1)\), tight moving-parity; feedback latch amplifies one transition edit to \(T-1\) errors, masking can make closed error 0, and symmetric feedback joint-observation TV can fail despite component TV 0. Bounded search over 12 component pairs × 729 environments found 0 raw-y feedback counterexamples.

**Causal states vs generative states (lane 9):** for stationary first-order Markov laws with positive support, causal states correspond bijectively to distinct transition rows and \(C_\mu\) is stationary mass entropy grouped by equal rows. Any finite HMM/deterministic-label chain needs \(k\ge\operatorname{rank}(P)\); for edge-emitting HMMs the minimum is the stochastic factorization rank. For every \(q\ge2\), an explicit rational 2-hidden-state reset HMM generates a stationary first-order process with \(q\) causal states, \(C_\mu=\log_2 q\), persistent bits \(\lceil\log_2 q\rceil\) vs 1, and exact minimum edge-HMM state count 2. For \(q\ge3\), \(C_\mu>1\) bit; all gaps diverge with \(q\). The Round-5B 2-vs-3 witness is reproduced with both entropy orderings. Caveats: finite-prefix vs stationary, positive support, initial support/transient beliefs, no global entropy minimality over all generator sizes. Independent audit verified \(M=3..6\) causal states with 2-state generators and a 2-state infinite-causal-state persistent-mode example (empty-history counts convention-dependent).

## 8. Stability and source/novelty boundary

The 10-agent Round-6 wave completed with no runaway processes after bounding; all 10 branches merged and **748 tests pass**. Combined with Rounds 1–5, total integrated ledger: **873 claims** (641 proved, 68 independently reproduced, 30 refuted, 98 conjectural, 36 numerically supported).

Source audit from Round 5/5B continues to apply: time-invariant vs free-clock is related to sequential vs time-varying decision/streaming models; partial-observation lower bounds connect to sequential don't-cares and partial OBDDs; compact predictors to Hankel/Myhill–Nerode/one-way communication; port partitions to treewidth/min-bisection/CP rank; linear CA grammar to Frobenius/arithmetic circuits; SLP query bounds to Lohrey/Bille et al.; library complexity to knapsack/caching; cascade error to amplification/data-processing; causal-vs-generator separation to HMM rank/causal-state theory. No new general lower-bound hierarchy was established; the narrow contributions are exact separations, tight bounds, and certified families.

## 9. Required closing summary

**Strongest defensible one-sentence answer:** Free-clock contextual minimization is strictly stronger than time-invariant realization with an unbounded additive \(\lceil\log_2 T\rceil\)-bit gap; partial observation/feedback split the lower-bound chain while total observation preserves its exact equality; exact prediction needs linear queries/communication except on restricted unary classes; unrestricted port rebundling collapses cut rank but not CP rank; additive CA families admit polynomial shift-DAGs with exact query costs; and causal-state count can diverge without bound from the minimal generative state count, while all remaining complexity measures reduce to declared task/minimization/accounting conventions rather than a new universal invariant.

**Worked example:** A 2-state `chain_family(T)` has free-clock cost 0 bits but time-invariant cost \(\lceil\log_2 T\rceil\) bits, showing the layer-specific clock is doing real work. For partial observation, P-W2 has strict \(D_{\mathrm{ow}}=1<C_{\mathrm{arb}}=2<Q_{\mathrm{lit}}=3\) bits. For port rebundling, GHZ\(_n\) and W\(_n\) have identical cut rank 2 on every cut but CP rank 2 vs \(n\). For causal/generative separation, a 2-state rational reset HMM generates \(q\) causal states with \(C_\mu=\log_2 q\) bits.

**Most damaging counterexample:** The free-clock collapse of Rounds 3–5 fails for time-invariant programs by an unbounded additive gap; partial observation breaks every single lower-bound equality; and no cut/entropy/statistical-complexity summary predicts contextual cost (identical output processes or cut profiles can have different costs). The surviving results are sharp but model- and accounting-indexed.

**Precise allowed operations:** explicitly declared time-invariant vs layer-specific replacement class; total vs partial/don't-care vs feedback coupling with initial sets and horizon; exact vs distributional vs approximate error; tensor port partitions with declared local dimension/field and CP/local replacement class; additive-CA vs general SLP/DAG representation with exact query/update/evaluation cost; and exact accounting for program/state/interface/encoder/table bits and runtime. No universal lower bound or physical exchange rate is asserted.

**Next experiment most likely to change the answer:** characterize time-invariant contextual complexity under partial observation/feedback (combining the Round-6 time-invariant gap with DC/feedback semantics), or prove a natural non-unary class where a cheap exact predictor exists—or prove a superpolynomial separation between causal-state count and minimal stochastic generator size under finite-prefix/stationary constraints with all support cases accounted.
