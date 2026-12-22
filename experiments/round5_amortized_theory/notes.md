# Round 5 lane 1 — Amortized shared-program realization economics

**Status labels:** proved, independently reproduced, numerically supported,
conjectural, refuted.  All results in this lane are exact finite algebra,
exact integer rations, or exhaustive finite enumerations; no numerical
floating-point evidence is used.

Lane files:

- `experiments/round5_amortized_theory/model.py` — exact affine cost model,
  threshold theorem implementation, relocation/MDL helpers, multi-rule
  independent optimization.
- `experiments/round5_amortized_theory/boolean.py` — truth-table conventions,
  canonical ROBDDs with exact runtime/compile statistics, exhaustive
  minimum-gate circuit search, explicit verified circuits.
- `experiments/round5_amortized_theory/witnesses.py` — exact small witnesses,
  representation schedules, accounting variants, structural-sharing examples,
  counterexamples, MDL comparison, classification.
- `experiments/round5_amortized_theory/run_all.py` — regenerates
  `results.json` and `manifest.json`.
- `experiments/round5_amortized_theory/claims.tsv` — lane claim ledger.
- `tests/test_round5_amortized_theory.py` — exact regression and certificate
  tests.

Reproduce:

```bash
python3 -m experiments.round5_amortized_theory.run_all
python3 -m pytest -q tests/test_round5_amortized_theory.py
```

The current run completes in roughly 2 seconds.

---

## 0. Result summary

For a declared representation, all requested resources separate into a shared
one-time part \(A(T,w)\) and a per-copy part \(B(T,w)\), so that
\[
  C(n,T,w)=A(T,w)+nB(T,w),
\]
the canonical \(M_{\mathrm{total}}(n)=M_{\mathrm{program}}+nM_{\mathrm{state}}\)
form when the per-copy effective cost includes runtime under a declared weight
\(w\).  Exact integer thresholds for two schemes are
\[
  C_A(n)<C_B(n)\iff n\,(B_B-B_A) > A_A-A_B,
\]
with complete integer/tie case analysis (Theorem 2).  Sharing an identical
table of any positive size is pure accounting deduplication: it wins exactly
for \(n\ge 2\) (Theorem 3).  State minimization \(w\to s\) with shared encoder
\(E\) wins iff \(n(w-s)>P+E\); charging the same encoder per copy erases the
gain (Theorem 3).  For independent distinct rules with equal multiplicity
\(m=n/k\), per-rule sharing wins iff \(mT>P\), equivalently \(k<nT/P\);
for \(n=24,T=8,P=16\) the exact threshold is \(k<12\) with a tie at \(k=12\)
(Theorem 4 and witness).

Genuine algorithmic tradeoffs are separated from accounting changes:
exact circuit gate minima and canonical BDD node counts show real structural
savings across distinct rules (e.g. Rules 232/23 separate exact gate minima
\(4+5=9\) versus an explicit 5-gate universal circuit; Rules 90/150 single
BDDs \(3+5=8\) nodes versus a 5-node shared union), but whether either shared
representation is optimal at finite \(n\) or \(k\) depends on charged selector
bits, root-pointer tables, node/gate encoding widths, and runtime/compile
weights.  A common-order shared BDD can even be larger than the sum of
individually optimized BDDs (Rules 27/92: 7 > 6), a genuine
representation-constraint tradeoff.  Two-part MDL matches the affine threshold
under fixed-length independent residuals, but diverges for repeated identical
copies and has no runtime/compile/interface coordinate.

---

## 1. Declared cost model

### 1.1 A representation

A **representation** (scheme) of a finite task/family is a record

\[
  R=(P,\;E_{\rm sh},\;s,\;L,\;c,\;e,\;G,\;K,\;\rho),
\]

with all quantities nonnegative and exact:

- \(P\): `program_bits`, shared compiled program storage (tables, compiled
  circuit storage, decision-diagram node table), counted once for all \(n\)
  copies.
- \(E_{\rm sh}\): `shared_encoder_bits`, shared encoder/interface/root-pointer
  table storage, counted once.
- \(s\): `state_bits`, per-copy persistent state bits.
- \(L\): `table_bits`, per-copy transition/output table bits (zero when the
  table is part of the shared program).
- \(c\): `copy_config_bits`, per-copy rule selector / root selector /
  configuration bits.
- \(e\): `copy_encoder_bits`, per-copy encoder/interface bits.
- \(G\): `gates`, compiled circuit gate count, reported separately from bits.
  When the scheme is a compiled circuit, \(P=G\cdot c_g\) for a declared
  bits-per-gate encoding \(c_g\); the raw gate count is always reported.
- \(K\): `compile_ops`, one-time offline compile work in declared operations.
- \(\rho\): `runtime_ops`, per-copy per-step online work in declared
  operations (may be exact average over a declared input distribution).

What is shared, per-copy, offline, and online is part of the declaration.
This mirrors the Round-5 guardrail: no silent moving of interface, encoder,
selector, or compile costs between schemes.

### 1.2 Cost functions

For \(n\) copies and \(T\) online steps per copy:

\[
  \begin{aligned}
  \mathrm{storage}(R,n) &= P+E_{\rm sh}
     + n(s+L+c+e),\\
  \mathrm{work}(R,n,T) &= K + nT\rho,\\
  C(R,n,T,w) &= \mathrm{storage}(R,n)+w\,\mathrm{work}(R,n,T)\\
    &= A_R(T,w)+nB_R(T,w),
  \end{aligned}
\]
with the declared bit-equivalent per-operation weight \(w\ge 0\), and

\[
  \begin{aligned}
  A_R(T,w) &= P+E_{\rm sh}+wK,\\
  B_R(T,w) &= s+L+c+e+wT\rho.
  \end{aligned}
\]

- \(w=0\) is **pure storage** (the default for all storage-only schedules).
- \(w>0\) is an explicit scalarization of bits and operations.  Runtime and
  compile counts are always reported separately; no claim identifies one
  operation with one bit physically.
- Pure online work is \(\mathrm{work}(R,n,T)\); pure compile work is \(K\).
- The prompt's \(M_{\mathrm{total}}(n)=M_{\mathrm{program}}+nM_{\mathrm{state}}\)
  is exactly \(A_R+nB_R\) at fixed \((T,w)\).  The model additionally records
  the split of \(B_R\) into persistent state, per-copy table, configuration,
  per-copy encoder, and runtime, and of \(A_R\) into program, shared encoder,
  and compile work.

`resource_vector` in `model.py` returns the full component breakdown.

### 1.3 Scope and units

- Counts are exact bits for storage/tables/programs/encoders, exact gates
  for circuits, exact declared operations for compile/runtime.
- Table bits are **explicit table storage**, not minimal circuit or BDD size.
- BDD node counts are reduced ordered BDD nonterminal nodes under a declared
  variable order; a node is charged \(c_n\) bits when converted to storage
  (`program_bits = nodes * c_n`).  No terminal node bit charge is included;
  it is a constant shared term that cancels in all comparisons.
- Circuit gate minima in this lane are exact for the declared basis
  \(\{\mathrm{NOT},\mathrm{AND},\mathrm{OR},\mathrm{XOR}\}\) with free
  inputs/constants 0,1, unlimited fanout, and the declared gate budget
  (exhaustive BFS).  Replacing this basis changes gate counts and is a scope
  change, not a theorem about all circuits.
- \(n\ge 1\) copies are independent unless explicitly stated.  If copies are
  synchronized with identical inputs and states, one can share the state
  register instead of provisioning per-copy state; that is a distinct
  degenerate accounting case discussed in §9, not assumed here.

---

## 2. Theorem 1 — affine decomposition and normalization

**Theorem 1 (affine decomposition).** For every declared representation \(R\),
fixed horizon \(T\), and weight \(w\), the total cost has the unique affine
form \(C_R(n,T,w)=A_R(T,w)+nB_R(T,w)\) with \(A_R,B_R\) above.  Consequently:

1. \(C_R(n+1)-C_R(n)=B_R\) (marginal cost independent of \(n\) and of all
   shared/compile terms).  The marginal cost is exactly the slope.
2. \(C_R(n)/n = B_R + A_R/n\) for \(n\ge1\).  It is strictly decreasing in
   \(n\) if \(A_R>0\), constant if \(A_R=0\), and tends to \(B_R\).
3. \(C_R(n+m)=C_R(n)+mB_R\), and \(C_R(2n)=2C_R(n)-A_R\).
4. Fixed-cost share \(A_R/C_R(n)\) is nonincreasing in \(n\); it equals 1 if
   \(C_R(n)=A_R\) and tends to 0 if \(B_R>0\).
5. **Normalization invariance:** for fixed \(n>0\),
   \(C_A(n)/n<C_B(n)/n\iff C_A(n)<C_B(n)\).  Per-region vs total
   normalization cannot change the winner at a fixed \(n\); only the
   interpretation of the fixed-cost share changes.  Comparing across
   different \(n\) is a different question.
6. **Lower-envelope concavity:** for a finite scheme set \(\mathcal S\),
   \(C_{\min}(n)=\min_{R\in\mathcal S}C_R(n)\) is the pointwise minimum of
   affine functions, hence concave on \(n\ge0\).  Let \(R_i\) win at \(n_i\)
   and choose ties by smallest slope \(B_R\).  If \(n_1<n_2\) and the slopes
   are \(B_1,B_2\), optimality gives
   \(A_1+n_1B_1\le A_2+n_1B_2\) and
   \(A_2+n_2B_2\le A_1+n_2B_1\); adding yields
   \((n_2-n_1)(B_2-B_1)\le0\), so \(B_2\le B_1\).  Thus the winning slope is
   nonincreasing in \(n\): as \(n\) grows the optimum can only move toward
   schemes with smaller per-copy effective cost.  A higher-slope scheme can
   only win on a finite prefix.
7. If \(B_A<B_B\), then \(A\) wins for all sufficiently large \(n\); if
   \(B_A=B_B\), the smaller shared part \(A_R\) wins for all \(n>0\)
   (ties only if both \(A_R\) and \(B_R\) coincide).

**Proof.** All identities are immediate algebra from the defining formulas.
The concavity/slope monotonicity argument is the displayed two-inequality sum.
The last two statements are immediate from \(C_A-C_B=(A_A-A_B)+n(B_A-B_B)\).
Exact finite-grid verification of all identities is in
`model_identity_certificate` (`results.json`): 576 affine identity checks,
1440 threshold brute-force checks, 192 relocation checks, 24 MDL and
24 multi-rule checks.

**Normalization guidance.** Report both total bits and per-region bits:
- total is the actually provisioned resource for finite \(n\);
- per-region \(B_R+A_R/n\) shows the fixed shared program amortization and
  makes clear that \(A_R\) vanishes only asymptotically (and \(wK\) amortizes
  as \(wK/n\), while its per-copy-step share is \(wK/(nT)\));
- bits/gates per region and compile time vs online lookup are different
  coordinates; §8 gives exact conditions for trading them.

---

## 3. Theorem 2 — exact two-scheme threshold

Let \(A,B\) be two representations at the same \((T,w)\), with
\[
  dP=A_A-A_B,\qquad dS=B_B-B_A.
\]
Then
\[
  C_A(n)-C_B(n)=dP-n\,dS,\qquad
  C_A(n)<C_B(n)\iff n\,dS>dP.
\]

**Theorem 2 (integer threshold classification).** For integer \(n\ge1\):

1. **\(dS>0\).**  \(A\) has a strictly smaller per-copy effective cost.
   - If \(dP\le0\): \(A\) wins for all \(n\ge1\) (if \(dP=0\), tie only at
     \(n=0\)).
   - If \(dP>0\): write \(q=dP/dS>0\).  \(A\) wins iff \(n>q\).
     If \(q\in\mathbb Z_{>0}\), \(B\) wins for \(1\le n<q\), the schemes tie
     at \(n=q\), and \(A\) wins for \(n\ge q+1\).  If \(q\notin\mathbb Z\),
     \(B\) wins for \(1\le n\le\lfloor q\rfloor\) and \(A\) wins for all
     \(n\ge\lfloor q\rfloor+1\).  There is no other integer threshold.
2. **\(dS=0\).**  \(A\) wins all \(n\ge1\) iff \(dP<0\), ties all \(n\ge1\)
   iff \(dP=0\), and never strictly wins iff \(dP>0\).
3. **\(dS<0\).**  \(A\) has a larger per-copy effective cost and can only win
   on a finite prefix.  Let \(d=-dS>0\).
   - If \(dP\ge0\): \(B\) wins all \(n\ge1\) (tie at \(n=0\) only if
     \(dP=0\)); \(A\) never strictly wins.
   - If \(dP<0\): write \(q=(-dP)/d>0\).  \(A\) wins iff \(n<q\).
     If \(q\in\mathbb Z_{>0}\), \(A\) wins \(1\le n\le q-1\), tie at
     \(n=q\), \(B\) wins \(n\ge q+1\).  If \(q\notin\mathbb Z\), \(A\) wins
     \(1\le n\le\lfloor q\rfloor\) and \(B\) wins \(n\ge\lfloor q\rfloor+1\).
     In particular if \(\lfloor q\rfloor=0\), \(B\) wins all \(n\ge1\).

**Proof.** All statements are the sign analysis of the linear inequality
\(n\,dS>dP\) over positive integers, including the equality point
\(n=dP/dS\) when it is an integer.  `threshold_summary` implements exactly
these cases with `Fraction`; `model_identity_certificate` checks the
prediction against direct evaluation for all pairs in a scheme grid at
\(n=1,\ldots,60\).

**No-cutoff corollary.** If the shared cost difference is zero and per-copy
savings are positive, the scheme strictly wins at \(n=1\).  If per-copy
savings are zero, the winner is independent of \(n\).  A finite nontrivial
threshold \(n_*>1\) requires \(dP>0\) and \(dS>0\) (higher shared cost but
lower per-copy cost), and then the exact first strict win is
\(n_*=\lfloor dP/dS\rfloor+1\) (tie at \(n=dP/dS\) if integer).

---

## 4. Theorem 3 — accounting relocation, deduplication, encoders

### 4.1 Relocation identity

**Lemma 3.1 (shared-to-copy relocation).** Moving \(X\) bits from shared
program storage to per-copy configuration/state, \((P,B)\mapsto(P-X,B+X)\),
changes total cost by
\[
  C'(n)-C(n)=(n-1)X.
\]
At \(n=1\) total cost is unchanged; for \(n\ge2\) total cost strictly
increases by \((n-1)X\).  Symmetrically, moving bits from per-copy to shared
decreases total cost by \((n-1)X\) for \(n\ge1\).

Proof: \((P-X)+n(B+X)-(P+nB)=(n-1)X\).  `relocation_checks` verifies 192
instances.

### 4.2 Identical-table sharing is pure deduplication

**Corollary 3.2.** Suppose scheme B stores a fixed table of \(T>0\) bits
separately in each copy and scheme A stores the same table once in shared
program storage, with identical per-copy state/common bits \(s\) in both:
\[
  C_B(n)=n(T+s),\qquad C_A(n)=T+ns,\qquad
  C_B(n)-C_A(n)=(n-1)T.
\]
Then A strictly wins iff \(n\ge2\), ties at \(n=1\), and loses at \(n=0\),
for every \(T>0\) and every \(s\ge0\).  This is a **change of accounting**
(deduplicating identical copies), not an algorithmic compression: the object
stored is unchanged.  `sharing_identical_table_examples` confirms the exact
threshold for \(T\in\{1,8,64\}\), \(s\in\{0,1,3\}\).

If each copy needs a selector of \(c\) bits to identify its rule/root, change
the shared scheme to \(P+n(s+c)\).  Then sharing wins iff
\[
  n(T-c)>P
\]
with exact integer threshold from Theorem 2.  If \(c\ge T\) and \(P\ge0\),
sharing never strictly wins.  The selector cost is metadata accounting unless
the selector performs genuine structural selection; it can nevertheless
reverse the winner at finite \(n\) (examples in §7).

### 4.3 Full-state vs minimized-with-encoder threshold

**Corollary 3.3 (minimization with interface cost).** Suppose
- full baseline: per-copy state \(w\), per-copy table \(L_f\), no shared
  encoder/program (or common shared terms that cancel), so
  \(C_F(n)=n(w+L_f)+C_0\);
- minimized shared scheme: per-copy state \(s\), shared program \(P\) (for its
  minimized table/circuit), shared encoder/interface \(E_{\rm sh}\), per-copy
  encoder \(e\), so
  \(C_M(n)=P+E_{\rm sh}+n(s+e)+C_0\).

Then
\[
  C_M(n)<C_F(n)\iff
  n\bigl[(w+L_f)-(s+e)\bigr] > P+E_{\rm sh}.
\]
Consequences:
- If per-copy saving \(\Delta=(w+L_f)-(s+e)\) is positive, there is a unique
  exact threshold \(n> (P+E_{\rm sh})/\Delta\); tie at equality if integer.
- If \(\Delta\le0\), minimization never strictly pays for any \(n\), no
  matter how small \(P+E_{\rm sh}\) is.
- Charging the encoder per copy (\(e>0\)) subtracts exactly \(e\) per copy from
  the saving; sharing it (\(E_{\rm sh}\)) converts a per-copy cost into a
  one-time threshold.  That shift can change existence and size of the
  win window and is an accounting/placement decision; the state/table saving
  \(w+L_f>s\) itself is an algorithmic reduction only if the minimized machine
  is genuinely smaller (proved in §6).

### 4.4 Compile vs runtime in the same algebra

For two schemes with the same representation terms except compile work and
runtime, put \(w>0\).  Then
\[
  dP_w=(P_A-P_B)+w(K_A-K_B),\qquad
  dS_w=(L_B-L_A)+wT(\rho_B-\rho_A)
\]
(with \(L\) also covering state/config/encoder differences), and Theorem 2
applies directly.  In particular a compiler with higher \(K_A>K_B\) but lower
runtime \(\rho_A<\rho_B\) and same storage wins iff
\[
  wT n(\rho_B-\rho_A) > w(K_A-K_B)+ (P_A-P_B),
\]
so compile work amortizes as \(1/(nT)\), program storage as \(1/n\), and
per-copy state/runtime do not amortize.  Setting \(w=0\) recovers pure
storage and ignores compile/runtime; reporting \(w>0\) results requires
declaring \(w\).

---

## 5. Theorem 4 — independent rules and distinct-rule thresholds

Suppose there are \(k\) distinct rule classes \(r=1,\dots,k\), with \(n_r\ge1\)
copies of rule \(r\), \(\sum_r n_r=n\).  For rule \(r\), let
- per-instance-table baseline cost be
  \(B_r(n_r)=n_r(T_r+S_r)\) (table \(T_r\) plus common per-copy bits
  \(S_r\));
- per-rule shared-program alternative be
  \(A_r(n_r)=P_r+n_rS_r\) (program \(P_r\) stored once; per-copy common bits
  \(S_r\)).

**Theorem 4 (separability).** If the \(k\) rule choices do not interact in
shared storage, the optimal total is
\[
  C_{\rm opt}(n_1,\dots,n_k)
   =\sum_{r=1}^k \min\bigl(n_r(T_r+S_r),\;P_r+n_rS_r\bigr).
\]
For rule \(r\), the shared program strictly wins iff
\[
  n_r T_r>P_r,
\]
ties iff \(n_rT_r=P_r\), and loses iff \(n_rT_r<P_r\).  Proof: the objective
is a sum of independent functions of \(n_r\); each term is the two-scheme
linear comparison of Theorem 2; choices cannot affect other rules' costs.

**Corollary 5.1 (uniform threshold in number of distinct rules).** If all
\(T_r=T\), \(P_r=P\), each rule has \(m=n/k\) copies (so \(k\mid n\)), then
\[
  \text{all per-rule programs shared}\iff \frac{n}{k}T>P
  \iff k<\frac{nT}{P},
\]
with a tie at \(k=nT/P\) when integral.  For \(n=24,T=8,P=16\),
\(nT/P=12\); the exact truth table is: shared chosen for every divisor
\(k\in\{1,2,3,4,6,8\}\), tie at \(k=12\), per-instance tables chosen at
\(k=24\).  With unequal multiplicities the decision is per rule:
\(n_r>P_r/T_r\).  The mixed example \([3,1,8,12]\) with \(T=8,P=16\) gives
winners \([A,B,A,A]\), 3 shared rules, total 56 bits.
(`multi_rule_independent_example`, `multi_rule_checks`.)

**Corollary 5.2 (flat table over k distinct rules).** For a combinational
rule evaluator with \(n=8\) copies and explicit \(T=8\)-bit truth tables,
a shared flattened table stores all \(k\) distinct rule tables once
(\(8k\) program bits) and uses a per-copy rule selector of
\(\lceil\log_2 k\rceil\) bits:
\[
  C_{\rm flat}(n,k)=8k+8\lceil\log_2 k\rceil,\qquad
  C_{\rm per-instance}=8n=64.
\]
The exact condition is
\[
  k+\lceil\log_2 k\rceil<8.
\]
Values: \(k=1,2,3,4\) shared wins (costs \(8,24,40,48\)); \(k=5\) is an exact
tie at 64; \(k=6,7,8\) per-instance tables win (72,80,88 vs 64).  If selectors
are free hardwired constants, the condition is \(k<8\): shared wins
\(k\le7\), tie at \(k=8\).  This is deduplication plus selector metadata, not
structural compression.

---

## 6. Small exact witness: 4-state raw machine → 2-state quotient

### 6.1 Machine, exact equivalence, and minimality

States \(q\in\{0,1,2,3\}\) (2 bits \(h,l\) where \(h=\lfloor q/2\rfloor\),
\(l=q\bmod 2\)), input \(a\in\{0,1\}\) (1 bit), Moore output = high bit
\(h\).  Transitions:
\[
  a=0:\ q\mapsto q\oplus 2,\qquad
  a=1:\ q\mapsto q\oplus 1,
\]
so bit-wise
\[
  h'=h\mathbin{\mathrm{XNOR}}a,\qquad l'=l\oplus a,\qquad
  \text{output}=h.
\]

The class map \(c(q)=h\) has two classes
\(A=\{0,1\}\), \(B=\{2,3\}\).  Check:
- output is constant per class (0 on A, 1 on B);
- \(a=0\) toggles high bit, so class next state is \(c(q)\oplus1\);
- \(a=1\) preserves high bit, so class next state is \(c(q)\).

Thus the quotient has state \(s\in\{0,1\}\) (1 bit),
\[
  s'=s\oplus(1-a)=s\mathbin{\mathrm{XNOR}}a,
  \qquad\text{output}=s,
\]
and every raw transition from every state in a class descends to the same
quotient transition.  By induction over input words the quotient output trace
equals the raw output trace from every initial state.  The executable
certificate checks all 8 state-input congruence pairs and 124 rollout cases
(all states, all input words of length 0..4).

Both outputs 0 and 1 occur (states 2,3 output 1; states 0,1 output 0), so a
1-state (0-bit) machine cannot realize the behavior.  The quotient has 2
states = \(\lceil\log_2 2\rceil=1\) persistent bit; hence the exact minimum is
2 states / 1 bit.  This is a genuine algorithmic reduction \(w=2\to s=1\).
The pair \((w,s)=(2,1)\) is the smallest state-bit pair with \(w>s\) and at
least two quotient classes (at least one bit is required to distinguish two
classes); 4 raw states is the full 2-bit state space.

### 6.2 Exact table, encoder, and circuit accounts

Explicit Moore table storage (transition: states × inputs ×
\(\lceil\log_2 \text{states}\rceil\); output: states ×
\(\lceil\log_2 \text{outputs}\rceil\)):

| machine | states | state bits | transition table bits | output table bits | table total | full per-copy |
|---|---:|---:|---:|---:|---:|---:|
| raw R | 4 | 2 | \(4\cdot2\cdot2=16\) | \(4\cdot1=4\) | 20 | 22 |
| minimal Q | 2 | 1 | \(2\cdot2\cdot1=4\) | \(2\cdot1=2\) | 6 | 7 |

Encoder table raw state → class: 4 entries × 1 bit = **4 bits** if stored as
an explicit table.  As a Boolean projection \(c(q)=h\) it is a wire with
0 gates; that difference is exactly the accounting sensitivity below.

Circuits in the declared basis:
- raw transition two outputs: \(h'=\mathrm{NOT}(h\oplus a)\) (2 gates),
  \(l'=l\oplus a\) (1 gate), total 3 gates; exact joint minimum **3**
  (exhaustive multi-output search);
- minimal transition \(s'=\mathrm{XNOR}(s,a)\): exact minimum **2** gates
  (2-variable exhaustive search), output is the state wire.

Runtime in declared ops per step: table lookup 1; minimal on-the-fly circuit
2 gate evaluations; raw on-the-fly circuit 3 gate evaluations.  Table
transition bits dominate raw/minimal storage; raw per-instance table is not
competitive with shared programs once copies multiply.

### 6.3 Exact threshold variants

Let the full-state on-the-fly baseline be \(C_F(n)=2n\) bits (block state
only; a shared local-rule program common to both schemes is excluded because
it cancels; runtime is reported separately).  The table below gives exact
criteria and integer switches; all are Theorem 2/3 instances and are checked
in `state_machine_accounting`.

| minimized scheme | storage \(C_M(n)\) | vs full \(2n\): win/tie | first strict win |
|---|---:|---|---:|
| shared table + shared encoder table (6+4) | \(10+n\) | win iff \(n>10\); tie 10 | **11** |
| shared table + free-wiring encoder (6+0) | \(6+n\) | win iff \(n>6\); tie 6 | **7** |
| shared encoder only, minimized on-the-fly (0+4) | \(4+n\) | win iff \(n>4\); tie 4 | **5** |
| shared table + per-copy encoder (6; e=4) | \(6+5n\) | never wins (\(6+5n>2n\)) | — |
| per-instance minimized table + per-copy encoder | \(11n\) | never wins vs \(2n\) | — |
| shared circuit (2 gates, 3 bits/gate) + shared encoder | \(10+n\) | win iff \(n>10\); tie 10 | 11 |

Against the per-instance raw full table \(22n\), most minimized schemes win
at \(n=1\); the nontrivial thresholds above arise only against the compact
full-state on-the-fly baseline \(2n\), matching the Round-4 phenomenon that
full-state on-the-fly storage is hard to beat until shared overhead amortizes.
The selected pure-storage schedule:
- \(n=1,\dots,9\): full-state on-the-fly (2n);
- \(n=10\): tie (20 = 20) full-state and shared minimized table+encoder;
- \(n\ge11\): shared minimized table+encoder (\(10+n\)).
Per-instance minimized tables (7n) are never optimal against the full-state
on-the-fly baseline; raw per-instance tables (22n) are dominated.

With declared runtime weight \(w=1\), \(T=1\):
full cost \(=2n+3n=5n\), minimized shared table+encoder cost
\(=10+n+n=10+2n\); minimized wins iff \(n>10/3\), first strict win \(n=4\)
(tie impossible).  The exact formula for general \(T,w\) is
\(n(1+2wT)>10\).

The genuine part is proven state/table reduction (4→2 states exact, 20→6
table bits) and circuit gate reduction; the existence and size of the finite
\(n\)-threshold is an accounting consequence of sharing the program and
encoder and excluding common terms.  Per-copy encoder and per-instance tables
erase the gain.

---

## 7. Structural sharing across distinct rules: BDDs and circuits

### 7.1 Exact representation definitions and certificate methods

**ROBDD.** For a fixed variable order \(\pi\), a reduced ordered BDD is a
DAG whose internal nodes are keyed by `(var, low, high)` with terminals
`0`,`1`; if `low == high` the node is eliminated (no node created).  Node
identity is structural, so the reduced DAG is canonical for \((\text{function},\pi)\).
The implementation builds the canonical node set from the truth table; node
count is the number of nonterminal nodes (terminals shared/free).  For 3
variables we enumerate all \(3!=6\) orders; for the 6-variable parameterized
affine function we enumerate all \(6!=720\) orders.  Reported minimum node
counts are therefore exact over all variable orders in those finite sets.
Runtime is the number of internal node decisions along a query path; average
decisions are exact rational over all \(2^m\) assignments; max is exact.

**Exact minimum circuits.** For 3-variable functions in the declared basis,
breadth-first search stores the set of all truth tables computed so far after
\(d\) gates.  At \(d=0\) free leaves are \(0,1,x_0,x_1,x_2\).  Each step adds
one gate computing `NOT(a)`, `AND(a,b)`, `OR(a,b)`, or `XOR(a,b)` on nodes
already available.  Any circuit of \(g\) gates topologically orders its gates
and appears as such a state path, and every generated state is realizable by
a circuit; hence the first depth at which a function appears is its exact
minimum gate count.  All 256 functions are reached by depth 5; state counts
per depth are `[1, 12, 138, 1642, 21415, 309402]`.  Exact distribution:
0 gates: 5 functions, 1: 12, 2: 42, 3: 112, 4: 73, 5: 12.  For 2 variables the
distribution is 0:4, 1:5, 2:7 (XOR 1 gate, XNOR 2 gates).  All explicit
circuits in witnesses are verified truth-table-by-truth-table in tests.

**Caveat.** These minima are for the stated basis, free constants/inputs,
unlimited fanout, and single-output circuits (multi-output exact search is
used only for the 3-gate raw transition).  Gate counts under another basis
(e.g. NAND or complemented edges) can differ; that is a representation
accounting choice, not an asymptotic theorem.

### 7.2 Rules 90 and 150: genuine BDD sharing

Rule 90 is \(l\oplus h\); Rule 150 is \(l\oplus c\oplus h\).  Exact
individual minima: 3 and 5 nodes, sum **8** nodes.  Under the common order
`(c, h, l)` the node sets satisfy \(N_{90}\subset N_{150}\): union is
**5** nodes, saving 3 nodes (37.5%).  The common order also attains both
individual minima.  (Under some other orders union is 6, so exact best common
order is reported in `results.json`.)

With node width \(c_n\) bits, selector charged 1 bit/copy for a shared
multi-root table, root pointers free, the three storage costs (common state
bits cancel) are
\[
  C_{\rm table}=8n,\qquad
  C_{\rm sep}=8c_n,\qquad
  C_{\rm shared}=5c_n+n.
\]
For \(c_n=3\): table \(8n\), separate 24, shared \(15+n\).  Exact schedule:
- \(n=1,2\): per-instance table (8 < shared 16 at \(n=1\); 16 < shared 17 at \(n=2\));
- \(n=3,\dots,8\): shared multi-root BDD (18..23 < 24 < table);
- \(n=9\): tie shared = separate = 24;
- \(n\ge10\): separate per-rule BDD programs (24 < shared).
If root-pointer table storage is charged (2 roots ×
\(\lceil\log_2(5+2)\rceil=3\) bits = 6 bits), shared cost becomes
\(21+n\): schedule is table for \(n=1,2\), a three-way tie at \(n=3\)
(24 = 24 = table 24), and separate wins \(n\ge4\) (24 < shared 25+).
If selectors are free hardwired (no per-copy config bits), shared is always
15, table is \(8n\), separate 24: table wins only at \(n=1\) (8<15) and
shared wins all \(n\ge2\).  Thus structural node sharing is genuine
(5<8, subset); the finite winning window and its reversal are entirely
selector/root accounting.

### 7.3 Rules 232 and 23: complement-pair circuits versus BDDs

Rule 232 is majority \(maj(l,c,h)=(l\land c)\lor(h\land(l\oplus c))\);
Rule 23 is its complement \(255-232=23\).  Exact exhaustive minimum gate
counts: **4** gates for Rule 232 and **5** for Rule 23, sum **9** gates.
An explicit universal 5-gate circuit computes
\[
  F(r,l,c,h)=maj(l,c,h)\oplus r,
\]
with \(r=0\Rightarrow\) Rule 232 and \(r=1\Rightarrow\) Rule 23; verified on
all 16 input combinations.  This is a strict 9→5 gate saving, independent of
sharing bits; below-5 minimality of the universal circuit is not claimed
(only that the explicit 5-gate program beats every separate 4+5 program).

For \(c_g=3\) bits/gate, selector charged 1 bit/copy, root/constants free:
\[
  C_{\rm table}=8n,\qquad
  C_{\rm sep}=9c_g=27,\qquad
  C_{\rm univ}=5c_g+n=15+n.
\]
Exact schedule:
- \(n=1,2\): per-instance table (8,16 < 17,18 and <27);
- \(n=3,\dots,11\): universal circuit (18..26 < 27 < table);
- \(n=12\): tie universal = separate = 27;
- \(n\ge13\): separate per-rule circuits (27 < 28+).
Free hardwired selector: universal=15; table wins at \(n=1\) (8<15<27) and
universal wins all \(n\ge2\) (15<16≤8n, 15<27).  General condition: universal
wins vs separate iff \(5c_g+n s_{\rm sel}<9c_g\), vs table iff
\(5c_g+n s_{\rm sel}<8n\); marking \(c_g\) or selector bits changes the
window exactly as Theorem 2 states.

Ordinary ROBDD negative result: Rules 232 and 23 each have 4-node minimal
ROBDDs (they are complement functions).  Under ordinary terminal-labelled
nodes their node sets are disjoint, so shared union is 8 = 4+4 with no
saving (complemented edges are outside this model).  Circuits supply the
structural sharing here; BDDs supply it for Rules 90/150.  Representation
compression is therefore genuinely representation-dependent, not an intrinsic
scalar of the rule.

### 7.4 Affine 8-rule family: BDD multi-root vs parameterized BDD

Family \(F_8\) of all homogeneous affine rules on 3 variables, in rule order
\[
  [0,\;170,\;204,\;102,\;240,\;90,\;60,\;150]
\]
(\(0\), \(h\), \(c\), \(c\oplus h\), \(l\), \(l\oplus h\), \(l\oplus c\),
\(l\oplus c\oplus h\)).  Exact individual OBDD minima:
\([0,1,1,3,1,3,3,5]\), sum **17** nodes.  Under the common order `(h,c,l)`
all individual minima are attained and the shared union is **10** nodes
(41% saving).  A single-root parameterized BDD for the 6-variable function
\(F(a_l,a_c,a_h,l,c,h)=a_l l\oplus a_c c\oplus a_h h\) also has exact
minimum **10** nodes over all 720 variable orders (best order
`(l, a_l, c, a_c, h, a_h)`, 47 Shannon splits), but its average query path
under uniform rule bits and inputs is **5** decisions (max 6), versus the
shared multi-root table's average **3/2** decisions over uniform rules and
inputs (max 3).  If rule bits are hardwired constants, a specialization /
pruning step recovers the multi-root runtime but requires a root pointer or
per-copy selector; if rule bits are dynamic per-copy registers, the
parameterized query pays the rule-decision path.

Root-pointer table if charged: \(8\cdot\lceil\log_2(10+2)\rceil=8\cdot4=32\)
bits shared.  Selector bits: 3/copy if charged.  With \(c_n=5\):
\[
  C_{\rm table}=8n,\quad C_{\rm sep}=17\cdot5=85,\quad
  C_{\rm multi}=50+3n,\quad C_{\rm param}=50+3n.
\]
Schedule (root pointers free, selector charged):
- \(n=1,\dots,9\): table;
- \(n=10\): exact tie table = multi-root = parameterized (80 = 80 = 80);
- \(n=11\): multi-root and parameterized shared (83 < separate 85 < table 88);
- \(n\ge12\): separate per-rule BDD programs (85 < 86+).
Charging the multi-root root table makes it 82+3n (never strictly beats
separate 85 for \(n\ge1\) at \(n=1\) it equals 85; table still wins until
\(n=10\), parameterized single-root still wins at \(n=11\) because it has no
root table).  Free hardwired selector: table wins \(n\le6\) (8n < 50 at
\(n=6\): 48<50), shared multi-root/parameterized wins \(n\ge7\) (50 < 56).
The exact node saving is genuine; the multi-root vs parameterized and
selector/root tradeoffs are accounting + runtime choices.

### 7.5 Indicator family: k-switch in number of distinct rules

Family \(I_k = \{2^0,2^1,\dots,2^{k-1}\}\): rules with a single 1 at truth
table index \(j\), i.e. minterm indicators.  Each individual rule has exact
minimal OBDD **3** nodes (any single satisfying assignment requires exactly
3 decisions); individual sum is \(3k\).  Exact best common-order shared union
node counts for \(k=1,\dots,8\) are:
\[
  3,\;4,\;6,\;7,\;10,\;11,\;13,\;14
\]
(always attained under `(h,c,l)`), so shared union is strictly below \(3k\)
for every \(k\ge2\).

One copy per distinct rule (\(n=k\)), node width \(c_n=3\), root pointers free:
- separate per-rule BDD programs: \(9k\);
- per-instance truth tables: \(8k\);
- shared multi-root BDD: \(3U_k + k\lceil\log_2 k\rceil\) if selectors are
  charged per copy, or \(3U_k\) if hardwired.

Schedules:
- **Selector free:** \(k=1\): table 8 < shared 9 = separate 9; for all
  \(k\ge2\): shared wins (e.g. \(k=2\): 12 < table 16 < separate 18; at
  \(k=8\): 42 < 64 < 72).  Exact threshold: table at \(k=1\), shared BDD for
  every \(k\ge2\).
- **Selector charged:** shared costs vs table \(8k\): \(k=1\) table (8<9);
  \(k=2\) shared (14<16); \(k=3\) exact tie shared=table=24 (separate 27);
  \(k=4\) shared (29<32); \(k\ge5\) table wins (45>40 at \(k=5\), 51>48,
  60>56, 66>64).  The selector width jumps from 1 to 2 at \(k=3\) and 2 to 3
  at \(k=5\), causing a **nonmonotone** switch sequence
  `table, shared, tie, shared, table, table, table, table`.
This is genuine structural BDD sharing (union < sum) whose winning set in
\(k\) is shaped by selector-width accounting.

### 7.6 Counterexample: shared order can be worse than separate programs

The correct general inequality for a **fixed** common order \(\pi\) is
\[
  U_\pi(F)=\Bigl|\bigcup_{f\in F}N_\pi(f)\Bigr|\le \sum_{f\in F}N_\pi(f).
\]
It does **not** imply \(U(F)=\min_\pi U_\pi(F)\le\sum_f N(f)\), because
different functions may prefer different orders.  Exact pair witness:
Rules 27 and 92 have individual minima 3 and 3 (sum **6**), but under every
common order the smallest union is **7** (best order `(h,l,c)` gives sizes
3 and 4; no common order attains both individual minima).  Forcing a shared
node table therefore costs 7 nodes, one more than two separately optimized
programs (6).  This is a genuine representation-constraint tradeoff: sharing
can save nodes only when subgraphs align under a common order; otherwise
per-rule orders or duplicated tuned programs can be strictly better.

---

## 8. Space-time tradeoff: table vs circuit vs BDD

Rule 232 (majority) exact statistics and declared compiler accounting:

| representation | program | gates/nodes | declared compile ops | runtime ops per query |
|---|---:|---:|---:|---:|
| explicit truth table | 8 bits | 8 entries | 8 (evaluate 8 entries) | 1 lookup |
| compiled circuit | \(4c_g\) bits | 4 gates | 4 (emit 4 gates) | 4 gate evals |
| canonical ROBDD | \(4c_n\) bits | 4 nodes | 13 (8 entries + 5 splits) | \(8/3\) avg (max 3) |

The compile ops are one declared deterministic compiler per representation,
not claims of optimal compiler work; changing the compiler shifts only
\(K\).  With common per-copy state omitted and horizon \(T\), total weighted
cost is \(C= P + wK + n wT\rho\) in this comparison.  Exact differences:

\[
\begin{aligned}
  C_{\rm table}-C_{\rm circuit}
   &= (8-4c_g)+w\bigl[(8-4)+nT(1-4)\bigr]\\
   &= (8-4c_g)+w(4-3nT),\\
  C_{\rm table}-C_{\rm BDD}
   &= (8-4c_n)+w\bigl[(8-13)+nT(1-8/3)\bigr]\\
   &= (8-4c_n)+w\bigl[-5-\tfrac53 nT\bigr].
\end{aligned}
\]

A scheme is strictly cheaper iff the corresponding difference is positive.
Consequences (all exact):
- Pure storage \(w=0\): circuit beats table iff \(4c_g<8\iff c_g<2\);
  BDD beats table iff \(4c_n<8\iff c_n<2\).  Encoding widths are decisive.
- \(c_g=1,w=1\): table−circuit \(=8-3nT\); circuit wins iff \(nT\le2\),
  table wins iff \(nT\ge3\).  Threshold in total copy-steps \(nT\),
  not in \(n\) alone.
- \(c_g=2,w=1\): storage ties (8=8), but circuit has lower compile ops
  (4<8) and higher runtime (4>1); difference \(=4-3nT\): circuit wins at
  \(nT=1\), table for \(nT\ge2\).  Even with equal storage, compile work
  creates a small-horizon circuit win.
- \(c_g=3,w=1\): difference \(=-4+4-3nT=-3nT<0\): table wins everywhere
  (circuit storage penalty exactly cancels compile saving and runtime is
  worse).  For general \(w\), at \(nT=1\) circuit wins only if \(w>4\).
- BDD with \(c_n=1,w=1/2\): difference \(=4+0.5(-5-5nT/3)
  =1.5-\frac56 nT\): BDD wins at \(nT=1\), table wins for \(nT\ge2\).
  With \(w=1,c_n=1\): difference \(=4-5-\frac53 nT<0\): table wins everywhere
  because the declared BDD compiler work (13 vs 8 ops) outweighs storage.
- At \(w=0\) with \(c_n=1\), BDD wins on storage alone; at \(c_n=2\),
  storage ties and BDD loses on runtime for \(w>0\).

Thus table vs circuit vs BDD is a genuine space-time/representation tradeoff
when node/gate encoding widths and weights are fixed, but many apparent
wins at tiny sizes are encoding-width or compile-work accounting effects.
No claim is made that 3-input truth tables model large CA wiring or physical
gate energies.

---

## 9. Comparison with two-part MDL

Two-part MDL is
\[
  L(M)+L(D\mid M),
\]
a prefix-code description length of data \(D\) using model \(M\).

**Exact correspondence (fixed-length independent copies).** Set
\(L(M)=P+E_{\rm sh}\) (shared model/program/encoder bits) and
\(L(D\mid M)=n(s+L+c+e)\) (per-copy residual bits), or in weighted form add
\(wK+w nT\rho\).  Then
\[
  \mathrm{storage}(R,n) = L(M)+L(D\mid M) = A_R+nB_R \quad (w=0).
\]
The model-selection threshold between two schemes is therefore exactly
Theorem 2: choosing a shared program versus per-instance tables is formally
the same affine tradeoff as choosing a two-part model with larger \(L(M)\)
and smaller \(L(D|M)\).  This is verified on the \(T=8,s=1\) example:
- per-instance: \(L(M)=0,\ L(D|M)=9n\);
- shared: \(L(M)=8,\ L(D|M)=n\);
- crossing \(8+n<9n\iff n>1\) (tie \(n=1\)), identical to the realization
  threshold.

**Four differences (not just repackaging):**
1. **Repeated data vs physical per-copy state.**  MDL can encode \(n\)
   identical copies by one copy plus a repetition count (about
   \(c+\lceil\log_2 n\rceil\) bits), while realization must provision
   \(n\,s\) independent persistent state bits whenever copies receive
   independent inputs and evolve separately.  For \(s=2,c=1\):
   \(n=2\): repeat code 2 vs state 4; \(n=8\): 4 vs 16; \(n=16\): 5 vs 32;
   \(n=32\): 6 vs 64.  Treating realization as MDL of a repeated data
   ensemble changes the resource being counted.  If copies are synchronized
   and identical, one shared state register is physically possible (fan-out);
   then \(B_R\) drops to 0 for state and the problem degenerates — a different
   declaration, not an algorithmic gain.
2. **Runtime and compile work are not description lengths.**  MDL has no
   term for per-step gate operations or one-time compiler work; our weighted
   model adds \(w(K+nT\rho)\) only under an explicit exchange rate, and always
   reports storage and work separately.  A shorter program can be slower per
   query (§8).
3. **Encoder/interface/root tables are design-time storage with placement
   choices.**  MDL has one \(L(M)\) budget; a shared encoder \(E_{\rm sh}\)
   versus per-copy encoder \(e\) changes whether a minimizer pays at all
   (Theorem 3.3 example: \(n=11\) vs never).  That placement is visible in
   two-part MDL only if one expands the model/data split, which changes the
   MDL object.
4. **Encoding-dependent lengths.**  MDL is code-length optimal over a model
   class; our bits-per-node/bits-per-gate are explicit engineering widths.
   BDD vs table wins can reverse with \(c_n\) at \(2\) bits/node (§8);
   MDL prefix code lengths would not leave that parameter unstated.

**Verdict.** Two-part MDL matches the affine amortization algebra and
correctly predicts thresholds when residuals are independent per copy; it is
not a substitute for per-copy state, runtime, compile effort, encoder
placement, or physical sharing conventions.  The lane's form
\(M_{\mathrm{program}}+nM_{\mathrm{state}}\) is best viewed as a
**resource-parametrized** two-part model, not ordinary MDL of the ensemble.

---

## 10. Change of accounting vs genuine algorithmic tradeoff

**Working criteria used here.**

- **Accounting change:** same internal functional representation/algorithmic
  object, but a resource is counted once vs \(n\) times, stored shared vs
  per-copy, charged as selector/root pointer/encoder width, or aggregated by
  a different normalization/coding convention.  Quantitatively, relocation
  changes cost by \((n-1)X\) and deduplication by \((n-1)T\); these can create
  or erase thresholds without any change in the size of the underlying
  object.
- **Genuine algorithmic tradeoff:** under consistent counting, one
  representation's intrinsic object (quotient states, exact circuit gates,
  canonical BDD nodes, runtime operations) is strictly smaller or uses a
  different space-time point, and the difference survives changing the
  shared/per-copy accounting choices (though the winning \(n,k\) threshold
  still depends on them).

| example | accounting part | genuine algorithmic part |
|---|---|---|
| identical table shared across \(n\) copies | \((n-1)T\) deduplication; threshold \(n\ge2\) for all \(T\) | none: same table, pure placement |
| flat table over \(k\) rules, \(n=8\) | duplicate-rule deduplication and selector bits; \(k+\lceil\log_2 k\rceil<8\) | none: no compression of distinct tables |
| 4-state → 2-state machine | shared vs per-copy encoder/table; threshold 11/7/5/never depending placement | exact state bits \(2\to1\), exact table \(20\to6\), exact gates \(3\to2\) |
| Rules 90/150 shared BDD | selector/root-pointer/\(c_n\) accounting determines window/reversal | strict node subset union \(5<8\) |
| Rules 232/23 universal circuit | selector and \(c_g\) determine table→univ→separate windows | exact separate minima \(4+5=9\) vs explicit universal 5 gates |
| affine 8-rule BDD | selector/root table/\(c_n\); dynamic vs hardwired rule bits; runtime weighting | union 10 < sum 17; parameterized BDD 10 nodes |
| indicator family | selector-width jumps create nonmonotone \(k\) switches | union \(14<24\) at \(k=8\); union < sum for all \(k\ge2\) |
| pair 27/92 BDD | common-order restriction vs duplicate per-rule programs | best common union 7 > individual optimized sum 6 |
| table/circuit/BDD Rule 232 | \(c_g,c_n,w\), compile-op convention, declared compilers | space-time tradeoff program vs gate/lookup decisions; exact \(4\) gates/\(4\) nodes |
| MDL repeat code | ensemble description vs per-copy realization | none; object scope differs |

Additional note on state minimization: the quotient state saving is genuine
(2-state minimality proved by both outputs occurring), but comparing it to a
full-state on-the-fly baseline is only fair if the baseline's local-rule
computation is included in the shared program/common terms; we explicitly
exclude common terms that cancel, and we separately show that charging a
per-copy encoder erases the win.  Conversely, if one charges per-copy full
tables vs shared minimized table+encoder, minimization wins at small \(n\)
because the table reduction is real; win windows must always be read with
the declared columns.

---

## 11. Minimality and scope of examples

- **Smallest sharing threshold:** \(n=2\) is the minimum possible nontrivial
  sharing threshold; identical-table sharing always achieves it for any
  \(T>0\).
- **Smallest nontrivial state-bit reduction with encoder:** \((w,s)=(2,1)\)
  is the smallest pair with \(w>s\) and at least two quotient classes.  The
  explicit 4-state witness realizes exact classes \(\{0,1\}\), \(\{2,3\}\)
  and exact minimal 2-state quotient; we do not claim exhaustive minimality
  over all 3- or 4-state machines with arbitrary input/output conventions.
- **Smallest distinct-rule structural sharing:** \(k=2\) is the minimum for
  sharing across distinct rules.  The pair Rules 90/150 gives strict BDD node
  sharing (5<8); the pair Rules 232/23 gives strict exact-circuit gate
  sharing (5<9).  Both are explicit two-rule witnesses.
- **Smallest non-sharing common-order counterexample:** pair 27/92 (k=2)
  shows common-order union can exceed individual minimum sum (7>6); no
  general \(U\le\sum N\) inequality is claimed.
- **Exact enumerations are finite:** 3-variable elementary CA rule truth
  tables (256 functions, 2–5 gates, six BDD orders), 2-variable functions
  (16 functions, ≤2 gates), the 6-variable affine parameterized truth table
  (720 orders), and the explicit finite machines/witnesses.  No exponent,
  asymptotic scaling law, or realistic hardware price is inferred from small
  sizes.

---

## 12. Negative results, boundaries, and open risks

- **Negative total accounting:** full-state on-the-fly storage \(2n\) beats
  every per-instance minimized table (\(7n\)) for all \(n\); only shared
  program/encoder variants cross it (at \(n=11\), or \(n=7,5\) depending on
  which overhead is shared).  Charging a per-copy encoder makes the
  minimized scheme never win against \(2n\).
- **Root-pointer/selector accounting matters:** charging a root table removes
  the strict shared-multi-root win for Rules 90/150 and removes the
  multi-root win in the affine family (parameterized single-root can still
  win at \(n=11\)); charging selectors creates finite windows and large-\(n\)
  reversals to separate programs.  Hardwired/free selector conventions
  eliminate those reversals.  These are accounting conventions, declared
  explicitly rather than hidden.
- **Encoded widths matter:** pure-storage BDD or circuit wins at tiny sizes
  require \(c_n<2\) or \(c_g<2\) bits/node/gate in the Rule-232 comparison;
  larger widths reverse storage dominance.  Gate/node counts are exact but
  encoding widths are declared parameters.
- **Representation-dependent compression:** complement pairs share BDD nodes
  only with complemented edges (not in this ordinary ROBDD model; 232/23 BDD
  union = 8 = sum), while 90/150 share BDD nodes; circuits share for 232/23
  but tie (3 vs 1+2) for 90/150.  No single representation is universally
  best.
- **Common-order cost:** shared BDDs must use one order; 27/92 shows a
  common-order union can be worse than two individually tuned programs.
- **MDL divergence:** repeated identical data compresses to
  \(O(\log n)\) metadata in MDL but not to fewer physical per-copy state bits
  under independent inputs; synchronized identical copies could share state
  (degenerate), which is a different model declaration.
- **Exact circuit scope:** basis-dependent and limited to ≤5 gates for
  3-variable functions; universal circuit 5-gate minimality below 5 was not
  searched/proved; the 9→5 saving only proves no separate-program solution
  can beat 9, while 5 is an achieved upper bound.
- **No CA coupled experiments in this lane:** the machine is a standalone
  finite transducer; local-rule operations are truth-table/circuit-level
  examples, not coupled ring exteriors.  Interface/encoder conventions from
  Round 4 are modeled abstractly by exact table bits; matching those exact
  Round-4 tables to CA blocks is lane 2/4/10 work.
- **Declared compiler ops are not optimal algorithms:** table/circuit/BDD
  compile op counts (8, 4, 13 for Rule 232) come from stated deterministic
  compilers; they illustrate scaling thresholds, not lower bounds on compile
  complexity.
- **Weighted scalarization is arbitrary:** all \(w>0\) results depend on the
  declared weight; pure storage and pure operation counts are always reported
  separately, and no energy/exchange-rate claim is made.

---

## 13. Claims and test evidence map

Lane-local `claims.tsv` records:

- `R5AMORT-001`: affine decomposition, normalization invariance, lower-envelope
  concavity/slope monotonicity (proved; model.py; model_identity_certificate;
  tests `test_affine_decomposition_identities`,
  `test_threshold_summary_matches_brute_force`,
  `test_lower_envelope_slopes_nonincreasing`).
- `R5AMORT-002`: exact two-scheme integer threshold and tie classification
  (proved; Theorem 2; `test_threshold_summary_matches_brute_force`).
- `R5AMORT-003`: relocation and identical-table sharing accounting identities
  (proved; Theorem 3; `test_relocation_and_identical_table_identities`).
- `R5AMORT-004`: encoder/minimization threshold formula and 4-state witness
  exact thresholds n=11/7/5/never (proved/exact; §6;
  `test_state_machine_quotient_and_tables`,
  `test_state_machine_accounting_thresholds`).
- `R5AMORT-005`: independent multi-rule optimization and \(k<nT/P\) distinct
  rule threshold; flat-table k-switch (proved/exact; §5;
  `test_multi_rule_independent_thresholds`,
  `test_flat_table_k_switch_accounting`).
- `R5AMORT-006`: exact gate minima in declared basis and exact BDD minima
  over all variable orders for 3-variable rules (proved by exhaustive search;
  §7.1; `test_circuit_minima_exhaustive_certificate`,
  `test_bdd_catalogue_and_runtime_statistics`).
- `R5AMORT-007`: genuine structural sharing and exact switch windows for
  Rules 90/150 BDD, Rules 232/23 circuit, affine family, indicator family
  (proved/exact; §7; tests `test_rule90_rule150_shared_bdd_windows`,
  `test_complement_pair_circuit_windows`,
  `test_affine_family_bdd_and_windows`,
  `test_indicator_family_k_switches`).
- `R5AMORT-008`: common-order sharing counterexample 27/92 (proved; §7.6;
  `test_order_mismatch_counterexample`).
- `R5AMORT-009`: table/circuit/BDD space-time and encoding-width threshold
  formulas (proved algebra; §8; `test_runtime_and_compile_thresholds`).
- `R5AMORT-010`: two-part MDL exact correspondence and divergence on repeated
  identical copies (proved; §9; `test_two_part_mdl_correspondence_and_divergence`).
- `R5AMORT-011`: accounting vs genuine tradeoff classification table
  (conjectural organizing classification with explicit examples; §10;
  `test_accounting_vs_tradeoff_classification`).
- `R5AMORT-012`: negative results/scope: per-copy encoder erases gain,
  root/selector/encoding accounting reverses winners, complement BDD no
  sharing, exact circuit basis scope (proved/supported; §12; tests
  `test_state_machine_accounting_thresholds`,
  `test_rule90_rule150_shared_bdd_windows`,
  `test_complement_pair_circuit_windows`,
  `test_runtime_and_compile_thresholds`).
