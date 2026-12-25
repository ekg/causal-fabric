# Round-24 flagship: delayed compatibility and the candidate law `(q+1) q^D`

## Declared clocked special class

Fix an alphabet size `q >= 2` and deadline `D >= 0`.  At each step `s`, the
source produces `X_s in [q]^2`; each of `m` streams emits one `q`-ary symbol
`Y_{i,s}=f_{i,s}(X_0,...,X_s)`.  Every pair of distinct streams must reconstruct
`X_s` from its two output histories through step `s+D`, uniformly over history
and input.  This is the **source-indexed emission special case** of the
endogenous event semantics: each source commitment carries at most one emitted
symbol per stream.  Once a primitive step coordinate is replaced by the chain of
source-commitment events, the same finite calculation is an event-order
statement; no global clock is needed to state or prove it (see
`endogenous_source_indexed_embedding`).

## Exact collision converse for all `q >= 2`

Fix a source history `h` through `s-1`.  Draw two independent uniform source
continuations from `h`; let `p_i(h)` be the probability that stream `i`'s
length-`D+1` output words starting at `s` coincide, and set
`C(h)=sum_i p_i(h)`.  There are `q^{D+1}` words, so by Cauchy–Schwarz
`p_i(h) >= q^{-(D+1)}` and `C(h) >= m q^{-(D+1)}`.

Condition on the first time-`s` source symbols (each in `[q]^2`):

* If the two symbols differ (probability `1-q^{-2}`), at most one stream can
  have colliding output words.  If two streams collided, their full output
  histories through `s+D` (the past `h` is shared) would be identical, yet the
  pair decoder would have to output two different `X_s`.
* If the two symbols are equal (probability `q^{-2}`), condition on the shared
  symbol, giving an extended history `h'`.  Each stream's step-`s` output then
  agrees by causality.  The collision probability of the remaining length-`D`
  output word is at most `q` times the length-`D+1` collision probability from
  `h'` (extending a word by one `q`-ary symbol reduces collision probability by
  at most a factor `q`, by Cauchy–Schwarz on the final coordinate).

Therefore for every `h`
`C(h) <= a + b * avg_x C(h+x)` with `a=1-q^{-2}`, `b=q^{-1}`, where the average
is over the `q^2` possible next source symbols.  Iterating for any finite
horizon `L` (no measure theory or supremum attainment) gives
`C(h) <= a(1-b^L)/(1-b) + b^L m`.  Since `0<b<1`, `C(h) <= m` and `b^L m -> 0`,
letting `L` grow yields `C(h) <= a/(1-b) = 1+1/q`.  Combining with the lower
bound proves `m <= (q+1)q^D` for every integer `q >= 2`.  The lane verifies the
exact rational algebra, the closed form against explicit backward iteration, and
that `m+1` violates the inequality, for `D=0..4` and `q=2..8`.

## Exact projective/truncated-power-series construction for prime powers

For a finite field `F_q`, work with causal formal power series in the delay
operator `z`.  Take the `q^{D+1}` first-class streams
`Y_a(z)=A(z)+a(z)B(z)` for all polynomials `a` of degree at most `D`, and the
`q^D` second-class streams `Z_b(z)=z b(z)A(z)+B(z)` for all `b` of degree less
than `D`.  The total is `q^{D+1}+q^D=(q+1)q^D`.

For any pair, the 2x2 causal transfer matrix has determinant:

* first/first: `a'(z)-a(z)`, nonzero with degree `<=D`;
* second/second: `z(b(z)-b'(z))`, nonzero of valuation `<=D` (because `deg b<D`);
* mixed: `1-z a(z)b(z)`, a unit (constant term 1).

Thus every determinant is `z^k u(z)` with `0<=k<=D` and `u(0) != 0`.  The
adjugate divided by the unit `u(z)` is a causal power series `C(z)` satisfying
`C(z) M(z) = z^k I`; its coefficients through time `s+k` depend only on outputs
through `s+k`, giving exact zero-error recovery with delay `k<=D`, fixed
initialization at zero past, and no recursion beyond the displayed causal
filter.  The lane verifies every stream pair for the declared small fields
(`q=2,3,4,5`, `D` as capped), including explicit truncated inverse-series
multiplication `C*M=z^k I` and determinant valuation histograms.  `q=4` uses
explicit GF(4) tables; prime fields use exact modular arithmetic.  No floats,
random sampling or timeouts are used.

## Scope beyond prime powers

The upper bound `(q+1)q^D` holds for every `q>=2`.  The construction is proved
for prime-power `q` (finite fields).  For arbitrary `q` the exact value is not
asserted: at `D=0` streams are pairwise orthogonal partitions of `q^2` into
`q` classes; `q+1` streams are equivalent to an affine plane of order `q`.
For `q=6`, Tarry's classical theorem (no two orthogonal Latin squares of order
6) rules out `4` streams, so the maximum is `3` (rows, columns, one Latin
square), not the upper bound `7`.  This is recorded as a source-cited scope
counterexample, not a claim of a complete composite-`q` classification.

## Endogenous interpretation and open frontier

The embedding check builds a finite causal poset with source-commitment events
forming a chain, stream emissions causally after their commitment and locally
ordered, and pair-decoder events after the two streams' emissions through `D`
subsequent commitments.  No event carries a global time coordinate.  If the
source-indexed emission restriction is removed, event occurrence/order/silence
can carry information and must be part of the declared observable trace; the
general asynchronous compatibility law remains open.
