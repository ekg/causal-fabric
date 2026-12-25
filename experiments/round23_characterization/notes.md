# Round-23 characterization classes and counterexamples

## 1. Finite feasibility: coordinate coverage iff theorem

For an instance whose demands are coordinate subsets, a finite deterministic
zero-error realization exists iff for every demand `d` and every source
coordinate `i in T_d \ S_d`, some observer in `R_d` observes `i`.

Proof: necessity: if no decoder observer observes `i`, changing only source `i`
leaves side info and every decoder message unchanged while changing the target;
sufficiency: each observer sends the raw vector of its observed source bits
(`q_v = 2^{t|O_v|}`), and the decoder reads target bits from side info or those
messages.  The lane exhaustively enumerates all `n=2` coordinate instances
with one or two observers (including unequal weights), checks raw forwarding on
all coverage-true cases, and an explicit indistinguishable pair on every
coverage-false case.

## 2. Exact cost for single-demand disjoint observations

If a single coordinate demand has side info disjoint from target and each
target coordinate is observed by exactly one decoder observer, weighted ceiling
cost is exactly
`C_t = t * sum_{v in R} w_v |T ∩ O_v|`.
Each observer's message must be injective on the `t` copies of the target bits
that only it observes, giving `H(M_v) >= t|T∩O_v|` and weighted lower bound;
raw identity forwarding attains it.  Overlapping observations and multiple
demands can induce genuine polymatroid/shared-coding effects and are explicitly
outside this exact formula.

## 3. Common-source full-recovery hypergraph collapse and integral-cut failure

For common-source observers (`O_v` all sources) with full-coordinate recovery
demands indexed by hyperedges, the Round-22 hypergraph collapse theorem gives
asymptotic cost per copy equal to the fractional vertex-cover value
`tau_f^w(H)` of the demand-edge hypergraph.  The 3-cycle hypergraph
(`{01},{12},{02}`) has fractional optimum `3/2` but integral vertex cover
optimum `2`.  Explicit codes: at `t=2` broadcast `(x0, x1, x0 xor x1)` has
pairwise recovery and cost `3=3t/2`; at `t=3` maps
`y0=x0` (`q=2`), `y1=(x1,x2)` (`q=4`), `y2=(x0+x1,x0+x2)` (`q=4`) have
pairwise injective meets and cost `5=ceil(3t/2)`.  Thus integral cut tier fails
asymptotically while fractional-cover collapse is attained.

## 4. Distributed XOR counterexample: exact 2t vs t

Two observers see disjoint independent `t`-bit sources `X` and `Y`; one demand
recovers the per-copy XOR `X xor Y`.  If a local map on `X` identifies `x1 != x2`,
fix any `y`: the decoder sees same messages `(f(x1),g(y))=(f(x2),g(y))` but must
output different `x_i xor y**.  Hence both local maps must be injective, with
entropy/capacity `>=t` each; identity maps attain cost `2t`.  A common-source
observer seeing both sources sends `X xor Y` at cost `t`.  Thus distributed
observation has exact normalized cost 2 vs common-source 1 for all `t`; this
persists beyond finite-block accidents.  It shows that coordinate coverage alone
does not determine asymptotic cost.

## 5. Relationship to the Shannon-surviving family

The 11-message multiple-unicast index-coding instance in the sibling separation
lane gives an explicit family with Shannon relaxation value `5/2`, exact
Zhang–Yeung lower bound `28/11>5/2`, and explicit clique-cover upper `3`; it is a
persistent gap that survives every Shannon inequality.  This lane supplies the
characterization classes and counterexamples needed to see why simple coverage,
integral cuts, and Shannon-only relaxations do not characterize general
observation-demand cost.

## Open frontier

General iff/normalized-cost characterization for arbitrary observation-demand
hypergraphs, overlapping-observation weighted polymatroids/multiple demands,
exact nonlinear capacity for the 11-message family, arbitrary capacities and
alphabet regimes, and the full non-Shannon/copy-lemma hierarchy remain open.
