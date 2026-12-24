# Round-21 lane `round21_ca_resource` — CA, layout and interface resources

Owner `round21-ca-resource`; baseline `d5e9a35`; exact `int` arithmetic only;
self-contained.

## 1. Rule-150 exact finite certificates

For 4<=n<=16 with `3` not dividing `n`, the cyclic ring
`GF(2)[S]/(S^n+1)` and `P_n=1+S+S^{-1}`, `Q_n=sum_{i=-k}^k S^{3i}`,
`k=floor((n-1)/3)`, are computed with bitmask polynomial multiplication.  All
nine rows satisfy exact `P_n Q_n=1` and `Q_n=P_n^{d_n-1}` (`d_n` computed in
range).  BFS over exact masks with radius-one generators `{S,S^{-1},P_n}` for
`n in [4,5,7,8,10,11,13,16]` (group sizes 8..341, cap 512) verifies
`D_1(P_n^j)=j` for canonical `0<=j<d_n` and the piecewise duality gap `0` at
`j=0`, `d_n-2j` for `0<j<d_n`.  The repaired `j=0` case is explicitly
verified for every BFS row.

## 2. Layout and resource/interface tradeoff

Monomial layout radius core `R_circ(S^a)=gcd(a,n)` (0 if n|a) gives exact
defect `n/2-2` for `a+b=n/2` with `4|n<=32` (all 8 rows pass).  General
all-n `R_circ`/`R_tw` maxima remain open as recorded in Round 20.

For the star interface model `K_{1,k}`: constants allowed gives base center
discrete `q=4` (2 bits) and leaves constants (`0`); constants forbidden forces
every leaf `q>=2` and edge product `q_c q_l>=4`, so center `q_c>=2` and cost
`k+1` bits (gap `k-1`); in `t` copies the same gives `2t+k-1` versus `2t`
(proved in `round21_regularization`).  This is an exact interface-support
resource tradeoff: uncharged fanout is cheap only when free zero-class leaves
are permitted.

## 3. Open ledger preserved

All-n odd Rule-150 orders/`sup D_n/n`, all-n `D_n` classification, nonlinear
no-shortening/open matched pairs, general all-n `R_circ`/`R_tw` maxima, and
general control/interface/infinite-history resource laws remain explicitly
open.  Bounded finite certificates are not promoted to all-`n` or asymptotic
claims; no priority claim is made.
