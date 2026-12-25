# Causal Compatibility and Necessary Memory

**Maximum-capacity saturation, the \(q^{2D}\) state law, and endpoint decoding**

## Abstract

For the finite deterministic source-indexed causal compatibility class, we prove
that every encoder attaining the collision upper bound \(M_q(D)=(q+1)q^D\) at
equality-attaining points (prime powers; for composite q equality can fail, e.g.
q=6,D=0 has at most 3 streams by Tarry) must saturate every inequality in the
collision converse.  Consequently each stream's
length-\((D+1)\) output word is uniform under uniform source continuations, and
any two continuations differing in their first source commitment collide on
exactly one stream.  From these equality conditions we prove the exact joint
state lower bound \(S\ge q^{2D}\), independently of linearity and allowing
time-varying/nonlinear implementations under explicit state accounting.  The
projective construction over a finite field stores the last \(D\) source pairs
and attains the bound at equality-attaining prime-power points, so there
\(S_{\min}=q^{2D}\) and \(M=(q+1)\sqrt{S_{\min}}\); composite-q equality
is not claimed.  We also correct the Round-24 \(D=1\) memory note:
the second projective class contains all \(q\) constant elements \(b\in F_q\),
not only \(b=0\).  Exact finite-field checks calibrate saturation, decoder
endpoints and small-case rigidity; we also classify the complete suboptimal
Pareto region of the declared projective polynomial subfamilies, prove equality
state-transition rigidity, separate shared from private/local memory, verify
scalable GF(2,3,4,5) synthesis by exact row-span elimination, and calibrate
nonlinear and nonstationary phase encoders.  General asynchronous network
capacity is replaced by the cut-residual profile law in the companion
manuscript; arbitrary nonlinear encoder classification beyond the declared
scoped classes remains a research direction.

## 1. Operational model and collision converse

Fix \(q\ge 2\), \(D\ge 0\).  At each commitment \(s\), the source emits
\(X_s\in[q]^2\).  A deterministic causal encoder has a finite joint state set
\(\Sigma\), transition \(\sigma_{s+1}=T_s(\sigma_s,X_s)\) and outputs
\(Y_{i,s}=g_{i,s}(\sigma_s,X_s)\), with all accessible past information
represented in \(\sigma_s\) (time-varying maps are allowed).  Every pair of
distinct streams recovers \(X_s\) from its output histories through commitment
\(s+D\).

For a reachable history \(h\), let \(p_i(h)\) be the collision probability of
stream \(i\)'s length-\((D+1)\) output word under two independent uniform source
continuations from \(h\), and \(C(h)=\sum_i p_i(h)\).  There are \(q^{D+1}\)
output words, so Cauchy-Schwarz gives \(p_i(h)\ge q^{-(D+1)}\) and
\(C(h)\ge m q^{-(D+1)}\).  Splitting on whether the first source symbols agree
yields the finite-average recurrence
\[
C(h)\le (1-q^{-2})+q^{-1}\operatorname{avg}_x C(hx).
\]
Iterating a finite horizon \(L\) and letting \(L\to\infty\) using the elementary
bound \(q^{-L}L\le 1\) gives \(C(h)\le(q+1)/q\), hence
\(m\le(q+1)q^D\).

## 2. Saturation lemma

Assume \(m=(q+1)q^D\).  The lower bound \(C(h)\ge(q+1)/q\) and upper bound
\(C(h)\le(q+1)/q\) coincide for every reachable history \(h\).  Equality in
Cauchy-Schwarz forces every \(p_i(h)=q^{-(D+1)}\); for a finite deterministic
map to \(q^{D+1}\) words this is equivalent to every output word having equal
fiber size \(q^{D+1}\), i.e. uniform distribution of each stream's next
\(D+1\) symbols.

In the first-symbol split, if the two first source symbols differ, at most one
stream can have equal output words: two would give a pair decoder identical
output histories for two different \(X_s\).  The first term in the recurrence is
bounded by \(1-q^{-2}\); equality forces the number of colliding streams to be
exactly one for **every** pair of finite continuations with different first
source symbol (all finite continuations have positive uniform probability).

## 3. Memory theorem

Consider the \(q^{2D}\) source histories of length \(D\) following a fixed common
past, and their encoder states at the resulting commitment.  Suppose distinct
histories \(h,h'\) end in the same state.  Let \(t_0\) be their first differing
commitment and let \(W\) be the length-\((D+1)\) output window beginning at
\(t_0\).  Append the same future source inputs after the histories.  Because the
states coincide, all streams agree from the merge time onward, so the unique
stream \(i\) whose output word on \(W\) matches must be the unique stream matching
on the divergence segment before the merge.

Now append independently chosen future inputs instead.  All other streams already
differ inside the divergence segment; exact-one-collision forces stream \(i\) to
match on the whole window \(W\) for every pair of future continuations.  The
future segment of \(W\) has length at least 1, and the uniform-output property
at the merged state implies stream \(i\)'s output prefix is nonconstant.
Contradiction.  Thus all \(q^{2D}\) histories have distinct states, so
\[
S\ge q^{2D}.
\]
The argument does not use linearity or stationarity; it uses only deterministic
state sufficiency, causality and the saturation properties.  For time-varying
encoders, the state set at each fixed time after \(D\) commitments must still
contain at least \(q^{2D}\) elements.

## 4. Construction, endpoint checks, and the \(D=1\) erratum

The projective family over \(F_q[z]/(z^{D+1})\) consists of first-class streams
\(Y_a(s)=A_s+\sum_{j=0}^D a_jB_{s-j}\) (degree \(\le D\)) and second-class
streams \(Z_b(s)=B_s+\sum_{j=0}^{D-1} b_jA_{s-1-j}\) (degree \(<D\)).
Over a finite field \(F_q\), storing the last \(D\) source pairs requires and
uses \(q^{2D}\) states, so
\[
S_{\min}=q^{2D},\qquad M=(q+1)q^D=(q+1)\sqrt{S_{\min}}
\]
at equality-attaining prime-power points of this class (composite q is not
claimed to attain equality).  Storage bits are
\(\lceil 2D\log_2 q\rceil\).

At \(D=1\) the second class is indexed by all \(q\) constants \(b\in F_q\), so
both \(A_{s-1}\) and \(B_{s-1}\) are needed; the Round-24 suggestion that only
\(b=0\) occurs is erroneous and is superseded by this erratum.  Exact finite-field
checks verify uniform saturation, exact-one collision, pair-output endpoint
determinants and construction state counts for declared \(q,D\) grids.  D=0
binary nonlinear rigidity (three balanced partitions) and memoryless D=1 collapse
(max 3 streams vs 6) are also exact calibration.  The declared projective subfamily Pareto region, equality state-transition
rigidity, private/local memory tradeoffs, scalable GF synthesis and exact
nonlinear/time-varying labs are in Sections 5-6; arbitrary nonlinear all-parameter
classifications beyond these scoped theorems remain research directions.

## 5. Formal status

The saturation proof and memory lower bound are mathematical proofs; the
all-D operational collision recurrence, stream upper bound, saturation equality
conditions, pairWordDecoder endpoint equivalence and memory lower bound are
formalized in Lean `CausalOperationalCollision.lean`; the genuine finite-field
projective encoder instance with kernel-checked `Decodes`/`PairWordDecoder`,
q^(2D) state count, all-D equality history-state bijection and inverse-identity
bridge is formalized in `CausalProjectiveOperational.lean` for the fixed step/out
(time-homogeneous) operational encoder model; the general-D state-injection
lemma is in `CausalOperationalGeneral.lean`, and the all-D algebraic projective
construction/decoder identity is in `CausalProjective.lean`.  Time-varying
operational encoders are covered by the mathematical proof (with per-time state
sets) and by the Lean phased state-slice theorem
`CausalTimeVarying.phased_memory_lower_bound`; bounded exact Python checks are
calibration, not proofs of all-parameter statements.


## 6. Complete suboptimal projective region, rigidity and scalable synthesis

For the declared projective polynomial family, a stream subfamily has exact
resource profile: first-class coefficients of lag `d_B` require last-`d_B`
B-history; second-class coefficients of lag `d_A-1` require last-`d_A`
A-history; shared state count is `q^(d_A+d_B)` when both classes are present
(or the corresponding one-sided power when only one class is present).  Pair
delays are exact: first-first delay is the valuation of `a-a'`, second-second
delay is `valuation(b-b')+1`, and mixed pairs have delay 0.  Exhaustive
enumeration of all nonempty subfamilies for q=2,D=0,1,2 and q=3,D=0,1 yields
the complete Pareto frontier (memory states vs maximum streams at delay <=D);
for example q=2,D=1 gives S=1 -> m=3, S=2 -> m=5, S=4 -> m=6, and q=2,D=2
gives S=1 -> 3, S=2 -> 5, S=4 -> 9, S=8 -> 10, S=16 -> 12.  The symbolic
pair-delay formula is cross-checked against exhaustive source-word decoder
tests on small grids.

At an equality-optimal encoder with exactly `q^(2D)` reachable states, the map
from length-D pair histories to states is injective and hence bijective.  For
the canonical suffix-shift construction, transition equals the last-D pair
shift, and explicit history/state/transition tables are verified.  Output maps
retain saturation freedom and extra states may be redundant; uniqueness of
transition relabeling/output dynamics for arbitrary equality encoders is not
claimed.  A shared shift-register buffer has `q^(2D)` states, whereas
summing private per-stream lag memories is strictly larger for D>=1 (exact
depth histograms/bit tables are recorded).

Scalable synthesis verification uses exact finite-field arithmetic over
GF(2), GF(3), GF(4) (non-affine arithmetic x^2+x+1) and GF(5): for every stream
pair up to q=2,D=5; q=3,D=3; q=4,D=2; q=5,D=2, Gaussian elimination verifies
that both current source-pair coordinates lie in the row span of pair outputs
through delay D (up to 11,175 pairs checked).  The nonlinear lab uses a
non-affine GF(4) symbol permutation while preserving saturation, exact-one
collision and pair decoding, so saturation does not force linearity.  The
nonstationary phase lab over q=3,D=1 verifies uniform fibers, exact-one
collision and state injection at every phase; in Lean,
`CausalTimeVarying.phased_memory_lower_bound` formalizes the phase-D state-slice
lower bound from operational pair decoders with a derived local phase and no
external clock.


Open research directions: arbitrary nonlinear encoder classifications beyond equality saturation and the declared finite-field/grid scopes, and asymptotic/infinite-horizon extensions remain open research directions; bounded exact checks are not promoted to all-parameter impossibility claims.
