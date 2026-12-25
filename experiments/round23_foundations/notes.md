# Round-23 foundations: distributed observations, heterogeneous demands, and relaxation tiers

## Model contract

A finite instance `I = (X_0, V, D)` has base source set `X_0 = {0,1}^n` and t-block
input `X_t = (X_0)^t` (encoded by `n*t` bits).  Each observer `v in V` observes a
declared subset `O_v` of source coordinates in every copy and sends an arbitrary
deterministic local message `M_v` on the t copies of `O_v` with alphabet size
`q_v`.  A demand `d in D` has target coordinate subset `T_d`, receiver side
information subset `S_d`, and decoder-observer subset `R_d`; feasibility requires
that for all `x,x' in X_t`, equality of all `M_v(x)` for `v in R_d` and equality
of `x` on `S_d` imply equality of `x` on `T_d`.  Cost is
`sum_v w_v ceil(log2 q_v)` (ceiling bits, weights nonnegative integers).  All
checks use exact `int`/`Fraction` arithmetic; nonlinear maps and arbitrary joint
encoding across copies are allowed.

Demands may additionally declare GF(2)-linear target masks (per-copy parities,
including XOR) so heterogeneous functions are in scope alongside coordinate
targets.

Common-source full-recovery hypergraphs and standard index coding are special
cases: one observer can observe all sources and every receiver can use that
broadcast plus side information; distributed disclosures allow several observers
with partial observations and heterogeneous decoder sets.

## C_infinity and subadditivity

If an instance is repeated (t-block inputs, independent copies), concatenating
independent block maps multiplies alphabets and operates decoders blockwise:
`C_{t+s} <= C_t + C_s` whenever the costs are ceiling-bit sums.  Fekete's lemma
therefore gives `C_infinity = lim C_t/t = inf_t C_t/t` for the asymptotic family
when the limit is taken along the subadditive cost sequence.  For non-subadditive
single-instance variants we only assert finite-block bounds and use
`liminf`/`limsup` when needed; no small-block failure is promoted to an
asymptotic gap.

## Tier hierarchy

1. **Cardinality/cut/MAIS tier.**  Fixing sources outside a common-decoder set
   and varying a source set `S` forces the decoder-observer message tuple to
   separate all `2^{|S|}` assignments; hence
   `sum_{v in R} log2 q_v >= |S|`.  Per-demand target cuts are the special case
   `R=R_d`, `S=T_d` with side information disjoint from target.  The lane
   verifies the C5 cut `alpha(C5)=2` and the two-observer disjoint-observation
   identity code cost 2.
2. **Shannon polymatroid tier.**  Define variables for source subsets and message
   variables and impose normalization, monotonicity, all submodularity
   inequalities, deterministic message constraints, source independence, and
   decoder determinism.  The checker verifies normalized polymatroids exactly
   (`h(empty)=0`, monotonicity, all pair submodularity).  The 4-variable
   Round-22 polymatroid has all Shannon inequalities but Zhang–Yeung functional
   `-1`, so this tier is strictly larger than the entropic cone.
3. **Stronger non-Shannon/copy-lemma tier.**  Add valid universal entropic
   inequalities (Zhang–Yeung first; Ingleton for linear codes separately) or
   copy/auxiliary-variable arguments.  Validity of Zhang–Yeung is classical cited
   theorem; DFZ 2011 records auxiliary-variable/copy-lemma derivations in this
   tier, while Round-23 uses the classical Zhang–Yeung inequality directly and
   the separation lane independently constructs a Shannon-feasible entropy
   vector and a non-Shannon lower-bound certificate for a concrete 11-message
   operational instance.  Copy-lemma generalization remains an explicit open
   frontier rather than being claimed formalized here.
4. **Operational compatibility tier.**  Actual finite deterministic maps and
   decoders for a specified t-block are tested by exhaustive ambiguity checks.
5. **Asymptotic compatible organization tier.**  Limit/bounds via constructions
   and all-t lower bounds; for the Round-23 11-message index-coding instance,
   the Shannon relaxation value is `5/2`, the Zhang–Yeung lower bound is
   `28/11 > 5/2`, and an explicit clique-cover XOR scheme gives cost 3 per copy
   (asymptotic upper bound), so the failure of Shannon-only reasoning persists
   asymptotically even though the exact capacity is not claimed.

## Scope and open items

The foundation proves exact finite-model definitions, valid cut bounds, block
subadditivity, entropy-polymatroid verification, and tier separation witnesses.
It does not claim a general iff characterization of arbitrary distributed
observation/demand instances, exact nonlinear/linear capacity for arbitrary
families, or priority.  General observation-demand classification, exact
below-Shannon-cost scaling, richer non-Shannon hierarchies, and operational
constructions matching non-Shannon bounds remain explicit open frontiers.
