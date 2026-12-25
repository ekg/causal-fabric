# Round-24 higher-order causal recovery and chain-ring structure

## Generalized collision converse

For source alphabet size `q>=2`, source dimension `k>=2`, and delay `D>=0`,
each stream emits one `q`-ary symbol per source commitment and every `k` streams
must reconstruct the `k`-symbol source tuple within `D` subsequent commitments.
Define `p_i(h)` as the length-`D+1` output-word collision probability for stream
`i` under two independent continuations from history `h`, and `C(h)=sum_i p_i(h)`.
Cauchy–Schwarz gives `p_i(h)>=q^{-(D+1)}`, hence `C(h)>=m q^{-(D+1)}`.

If the first source tuples differ (probability `1-q^{-k}`), at most `k-1`
streams can have colliding output words: any `k` colliding streams would have
identical full output histories through the deadline and could not recover two
different source tuples.  If the first tuples agree (probability `q^{-k}`), each
first output symbol agrees by causality; conditioning on the shared tuple and
bounding the remaining length-`D` prefix collision by `q` times the shifted
length-`D+1` collision gives the finite-average recurrence

`C(h) <= a + b * avg_x C(h+x)`,
`a=(k-1)(1-q^{-k})`, `b=q^{-(k-1)}`.

Iterating a finite horizon `L` and using `0<b<1` gives the limiting bound
`C(h) <= a/(1-b) = (k-1)(1-q^{-k})/(1-q^{-(k-1)})`; combining with the lower
bound yields

`M_{q,k}(D) <= (k-1) q^{D+1} (1-q^{-k})/(1-q^{1-k})`.

For `k=2` this is exactly the flagship upper bound `(q+1)q^D`.  The lane
verifies exact rational closed forms and iteration for `q=2..5`, `k=2,3,4`,
`D=0,1`, including `m_floor+1` violation.

## Exact D=0 MDS reduction and binary cases

At `D=0`, for a fixed history every `k` output coordinates must determine the
`q^k` source tuple; hence a realization is exactly a `q`-ary MDS code of length
`m` and size `q^k` (equivalently, minimum distance `>=m-k+1` for linear or
nonlinear codes, after translating one codeword to zero).  This makes the
candidate bound not universally sharp:

- `q=2,k=3,D=0`: the candidate bound is `floor(14/3)=4`; the binary code with
  generator columns `e1,e2,e3,e1+e2+e3` (any 3 columns independent) gives
  `m=4`, so `M_{2,3}(0)=4` exactly.
- `q=2,k=4,D=0`: the candidate bound is `floor(45/7)=6`; the parity-check code
  with columns `e1,e2,e3,e4,e1+e2+e3+e4` gives `m=5` (any 4 independent), while
  `m=6` would give a binary length-6 size-16 code with minimum distance `>=3`.
  Exact maximum-clique search on the 64-word distance-`>=3` graph gives
  `A_2(6,3)=8<16` (branch-and-bound witness size 8), so `m=6` is impossible;
  therefore `M_{2,4}(0)=5` and the candidate bound is strictly non-sharp by 1.
  Any `m>6` MDS code would contain a 6-coordinate subcode with the same
  contradiction.

For `k=3,q=2,D=1`, an explicit five-row memory-1 transfer matrix over `F2[z]`
with row polynomials of degree at most one has the property that every three
rows have nonzero determinant of valuation at most one; exact adjugate/unit-
inverse checks modulo `z^5` verify `C*M=z^k I` for all ten triples, giving
`5<=M_{2,3}(1)`. The candidate converse gives at most `floor(28/3)=9`, so
`5<=M_{2,3}(1)<=9` and exactness remains open. The earlier GF(4) two-tick block
claim is refuted: a memoryless two-tick block with first-tick causality would
require a binary `(5,8,3)` code, impossible since exact `A_2(5,3)=4` (computed in `checks.binary_D0_MDS_analysis.A_5_3_exact` by the branch-and-bound distance>=3 clique routine). No
general `k>=3,D>0` exact law is claimed.

## Projective chain ring and determinant vs invariant factors

For `R_D=F_q[z]/(z^{D+1})`, the flagship stream set is exactly the projective
line `P^1(R_D)`: normalized forms `[1:a]` (`|R_D|=q^{D+1}`) and `[b:1]` with
`b` in the maximal ideal (`q^D`), total `q^{D+1}+q^D`.  The lane enumerates
unimodular pairs and normal forms over `R_D` for `q=2,D=1,2,3` and verifies
`|P^1(R_D)|=(q+1)q^D`.

For causal linear decoders over `F_q[[z]]`, determinant valuation is the sum of
Smith invariant-factor valuations and can overestimate actual maximum decoding
delay.  Two exact `F2[z]` examples are checked:

- `M2=[[z,z],[0,z^2]]`: determinant valuation `3`, determinantally-minimal
  invariant valuations `(1,2)`, inverse pole orders `(1,2,2)` (zero entry
  ignored), maximum actual delay `2 < 3`.
- `M3=z I_3`: determinant valuation `3`, invariant-factor valuations
  `(1,1,1)`, inverse `z^{-1}I_3` has maximum pole order/delay `1`.

Thus the largest invariant-factor valuation, not determinant valuation, is the
sharper decoder-delay bound; constructing optimal higher-order causal codes via
Smith forms/minors and exact `k>=3,D>0` capacity remain open frontiers.
