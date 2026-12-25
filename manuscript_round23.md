# Round-23 manuscript — Distributed observations, heterogeneous demands, and Shannon-surviving incompatibility

## Abstract

Round 23 extends the necessary-organization programme from common-source joint
encoding to **distributed observations and heterogeneous demands**.  We define a
finite deterministic zero-error model with independent binary sources per copy,
arbitrary local observer maps on observed subsets, receiver side-information
subsets, decoder-observer sets, and weighted ceiling-bit costs.  We prove exact
characterization classes (coordinate coverage iff finite feasibility; exact cost
for single-demand disjoint observations; common-source full-recovery fractional
cover collapse), calibrate persistent and classical separations (C5 5/2 vs 2,
distributed observation XOR 2t vs t, directed/undirected triangle, 2tL locality,
Vámos/Zhang–Yeung), and construct an explicit 11-message multiple-unicast
operational family whose asymptotic rate obeys `C_infty >= 28/11 > 5/2`, while
the Shannon entropy relaxation admits a feasible 12-variable polymatroid with
value `5/2`.  The strict gap `1/22` survives **every combination of Shannon
inequalities**, certified by an exact Zhang–Yeung linear-combination certificate
and an explicit 3-bit clique-cover code (`C_infty <= 3`).  All claims are
independently audited, with Rounds 1–22 preserved. [Tier 2/3]

## 1. Finite operational model

An instance `I=(n,V,D)` has independent binary source coordinates per copy and
`t` independent copies (`n*t` bits).  Observer `v` sees subset `O_v` of source
coordinates and sends an arbitrary deterministic local message `M_v` on the `t`
copies of `O_v` with alphabet size `q_v`.  A demand `d` specifies target
coordinates `T_d` (or GF(2)-linear masks including per-copy XOR), side
information `S_d`, and decoder-observer subset `R_d`.  Zero-error feasibility
requires equality of all decoder messages and side information to imply equality
of target.  Cost is weighted ceiling bits `sum_v w_v ceilLog2(q_v)`.

For repeated instances, block concatenation of independent maps multiplies
alphabets and decoders operate blockwise, so `C_{t+s} <= C_t + C_s`; Fekete
gives `C_infty=lim C_t/t=inf_t C_t/t` where the subadditive repetition family
applies.  No finite-block failure is promoted to an asymptotic claim.

**Relaxation tiers.** `Tier 0` cardinality/cut/common-decoder; `Tier 1`
Shannon polymatroid (normalization, monotonicity, all submodularity);
`Tier 2` valid non-Shannon/copy-lemma inequalities and linear representability
obstructions; `Tier 3` finite operational realizations; `Tier 4` asymptotic
compatibility `C_infty`.

## 2. Characterization classes and counterexamples

**Theorem 2.1 (coordinate coverage iff). [Tier 2, proved]**
For coordinate-target demands, a finite deterministic zero-error realization
exists iff for every demand `d` and every `i in T_d \ S_d` some `v in R_d`
observes `i`.  Necessity is the indistinguishable state pair differing only in
`i`; sufficiency is raw identity forwarding.  Exhaustive `n=2` enumeration over
all one/two-observer configurations confirms raw forwarding on every
coverage-true case and explicit indistinguishable pairs on every coverage-false
case. ∎

**Theorem 2.2 (single-demand disjoint exact cost). [Tier 3, proved]**
For one coordinate demand with `S_d ∩ T_d = ∅` and pairwise-disjoint observer
observations on `T_d`, `C_t = t * sum_{v in R_d} w_v |T_d ∩ O_v|`.  Each
observer's message must be injective on its uniquely observed target bits; raw
forwarding attains the bound.  Overlapping observations and multiple demands can
change the cost and are outside this formula. ∎

**Theorem 2.3 (common-source 3-cycle collapse calibration). [Tier 2/4, proved]**
Common-source observers observing all sources with full-recovery demands indexed
by hyperedges obey Round-22 fractional-cover collapse.  The 3-cycle
`{01},{12},{02}` has fractional cover `3/2`, while integral cut optimum is `2`.
Explicit `t=2` code `(x0,x1,x0⊕x1)` costs `3`; explicit `t=3` maps
`y0=x0 (q=2)`, `y1=(x1,x2) (q=4)`, `y2=(x0⊕x1,x0⊕x2) (q=4)` have pairwise
injective meets and cost `5=ceil(9/2)`; block repetition gives asymptotic rate
`3/2`.  Thus integral cuts fail while fractional-cover collapse holds. ∎

**Theorem 2.4 (distributed XOR exact separation). [Tier 3/4, proved]**
Two observers seeing disjoint independent t-bit sources and recovering per-copy
XOR require `C_t=2t`: if a local map identifies `x1≠x2`, fixing any `y` gives
identical decoder messages with different XOR, so both maps are injective.  A
common-source observer sends XOR at cost `t`.  Thus distributed observation
forces persistent normalized rate `2` versus common-source `1` for every `t`. ∎

Explicit counterexamples show coordinate coverage does not determine asymptotic
cost, integral cut bounds fail on 3-cycle hypergraphs, and Shannon-only bounds
fail on the 11-message family below.  General observation-demand combinations
remain open.

## 3. Explicit family surviving every Shannon inequality

**Instance.** Eleven independent binary messages `W1..W11` per copy with one
common broadcast observer and heterogeneous receiver side information; receiver
`i` knows all messages except `W_i` and its interference set:
`I1={W4,W5}`, `I2={W5}`, `I3=I4=∅`, `I5={W2}`, `I6={W2,W3}`,
`I7={W1,W3}`, `I8={W2,W4}`, `I9={W3,W4}`, `I10={W3,W5}`,
`I11={W4,W6}`.  This is the Sun–Jafar arXiv:1303.7000 Fig.1/Theorem 1
operational instance. [Tier 3]

**Theorem 3.1 (Shannon relaxation witness 5/2). [Tier 2, proved]**
Define 12-variable entropies at message scale 10 by
`h(W_A)=10|A|` and `h(Y,W_A)=10|A|+25 T(A^c)`, where `T` is the Sun–Jafar
polymatroid (singletons 2/5; seven listed pairs 3/5, others 4/5; ten listed
triples 4/5, others 1; `{2,3,4,5}` 4/5; remaining subsets 1).  All source
independence, `Y`-determinism, 11 decoder equalities, one-bit monotonicity and
all `8,386,560` unordered submodularity pairs check exactly; `h(Y)/h(W_i)=5/2`.
Thus the full Shannon polymatroid relaxation admits value `5/2`. ∎

**Theorem 3.2 (exact non-Shannon lower bound 28/11). [Tier 2, proved]**
For any deterministic zero-error t-block code let
`T(E)=H(Y|W_{E^c})`.  Decoder exactness gives `T(E∪{k})=T(E)+1` for
`E⊆I_k`, `T(0)=0`; `T` is monotone/submodular; alignment-pair Fano gives
`H(Y)-T(pair)>=1`; applying the classical Zhang–Yeung four-group inequality in
two assignments gives `zy1(T)>=0`, `zy2(T)>=0`.  The exact linear combination
in `experiments/round23_separation/core.py` and `Round23.lean` yields
`P22`, `P29`, `P30`, `(P29+P30)/2`, and finally
`11*T(full) - 28*T(singleton) >= 0`.  Hence `C_t/t >=28/11` and
`C_infty >=28/11` for every t. ∎

**Theorem 3.3 (explicit operational code and strict gap). [Tier 3/4, proved]**
The three message cliques `{6,7,8,9,10}`, `{1,2,9,10,11}`, `{3,4,5}` cover all
messages and each receiver knows clique peers; broadcasting their three XORs
uses 3 bits per copy.  Exhaustive 2048-state verification gives 8 broadcast
classes, uniform fiber 256, all 11 decoders; block repetition gives
`C_infty <= 3`.  Therefore
`28/11 = 2.54545... <= C_infty <= 3` while the Shannon relaxation value is
`5/2 = 2.5`, so the strict gap `28/11-5/2 = 1/22` survives **all** Shannon
inequalities.  Exact `C_infty` over arbitrary deterministic codes remains open in
`[28/11,3]`; the paper's 13/5 linear upper construction is not independently
verified here, while Lean `Round23Linear` proves the matching unconditional
linear lower bound `13t<=5H` (rate `>=13/5>5/2`) for every feasible linear
t-block realization. ∎

## 4. Calibrations, solvers and campaigns

- **C5 calibration** reproduces scalar 3-bit code (32 states, 8 classes), t=2
  vector rate 5/2 (1024 states, rank 5, 32 classes), MAIS cut 2, and exact
  Shannon combination `2H(Y)-5t>=0`, giving `C_infty=5/2>2` (Shannon tight).
- **Directed/undirected triangle:** K3 rate 1 vs directed 3-cycle rate 2 with
  exact entropy identity; **XOR** exact `2t vs t`.
- **Locality/layout:** swap across L cuts requires `2tL` bit-crossings; four-site
  layout conflict min shared 8 vs separate 6 (gap 2 across all 24 permutations).
- **Non-Shannon/matroid tiers:** 4-variable ZY polymer satisfies all Shannon
  inequalities with ZY functional `-1`; V8 rank-4 matroid satisfies matroid
  axioms with Ingleton defect `-1`.
- **Solvers/catalogue:** independent primal active-set LP solver A and dual
  packing solver B agree on 12 bounded cases with exact Fraction witnesses and
  strong-duality verification; an independent labeled-map operational solver
  differential covers 10 finite cases; 5 metamorphic checks; 260 systematic
  n=2 coverage cases with indistinguishable witnesses; CAT-01..CAT-10 catalogue
  fields are mechanically cross-checked against local exact recomputations and
  committed sibling evidence, with explicit tier columns and strongest failed
  relaxation.
- **Lean:** Mathlib-backed `Round23Model.lean` formalizes the full finite
  observation/demand model, relaxation tiers, coverage iff theorem and disjoint
  single-demand exact cost; `Round23.lean` proves unconditional all-t
  distributed XOR `2t vs t`; `Round23Linear.lean` proves the 11-message linear
  operational-to-conditional-rank profile reduction, Ingleton's subspace
  inequality, and unconditional `13t<=5H` (rate `>=13/5>5/2`) with no unproved
  inequality hypotheses.  Python lanes exact-certify the general arbitrary-code
  Zhang–Yeung lower bound with classical ZY cited and independently audited.

## 5. Sources, audits, novelty and open frontier

Primary source Sun–Jafar arXiv:1303.7000/2015 was fetched as PDF and e-print tar
with byte SHA-256 hashes; Fig.1(c) interference list was read from rendered
source figure PDF.  Zhang–Yeung 1998, DFZ 2011, Boston–Nan 2020 and Vámos
secondary records include hashes/caveats; originals Ingleton 1971/Vámos 1968
unretrieved.  Adversarial audit recomputes critical witnesses, verifies
manifests/hygiene/scope/cross-lane consistency and records discrepancy ledger
D-R23-01..07 with no blocking unremediated discrepancy.  Rounds 1–22 root
claims/manifests/docs remain preserved unchanged.

Novelty is conservative: C5, directed triangle, MDS/fractional cover, ZY,
Ingleton/Vámos and locality principles are classical prior art; the narrow
Round-23 contribution is their exact operational/observation-demand synthesis,
coverage/disjoint-cost characterization classes, explicit 11-message
Shannon-relaxation witness plus exact ZY lower certificate and independent
verified clique code, and exact solvers/audit correspondence.  No priority,
completed-theory, physics, biological or agency claim is made.

Open frontier: general observation-demand asymptotic classification; exact
`C_infty` of the 11-message family; arbitrary alphabets/capacities; overlapping
observation weighted polymatroids; stronger non-Shannon/copy-lemma families;
and nonlinear/linear operational hierarchies.
