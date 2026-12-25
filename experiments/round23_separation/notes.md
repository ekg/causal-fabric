# Round-23 operational separation surviving every Shannon inequality

## Operational family

We use the 11-message multiple-unicast index-coding instance of Sun–Jafar
(arXiv:1303.7000 / IEEE TIT 61(6):3041–3063, 2015), Fig. 1(c) and Theorem 1.
Messages `W1,...,W11` are independent uniform bits per copy; one common
broadcast observer sees all 11 bits each copy.  Receiver `i` demands `W_i` and
knows all messages except `W_i` and its listed interference set:
`I1={W4,W5}`, `I2={W5}`, `I3=I4=∅`, `I5={W2}`, `I6={W2,W3}`,
`I7={W1,W3}`, `I8={W2,W4}`, `I9={W3,W4}`, `I10={W3,W5}`,
`I11={W4,W6}`.  In the Round-23 model this is the full-observation single
broadcast observer special case; `t` independent copies give `11t` source bits.

## Exact Shannon relaxation witness: 5/2

Let `T(E)` be the Sun–Jafar polymatroid on message subsets:
`T(∅)=0`, `T({i})=2/5`, pairs in
`{(1,3),(2,3),(2,4),(3,4),(3,5),(4,5),(4,6)}` are `3/5`, pairs otherwise `4/5`,
listed triples (in Eq. (4)) are `4/5`, triples otherwise `1`, the four-set
`{2,3,4,5}` is `4/5`, and all remaining subsets are `1`.  Define a 12-variable
Shannon vector at message scale 10:

- `h(W_A) = 10|A|`,
- `h(Y ∪ W_A) = 10|A| + 25 T(A^c)`.

Then `h(Y)=25`, so normalized `H(Y)/H(W_i)=25/10=5/2`.  All source
independence, broadcast determinism `h(Y,W_all)=h(W_all)=110`, and all 11
decoder equalities `h(Y,W_{K_i∪{i}})=h(Y,W_{K_i})` hold, where
`K_i = all \ ({i}∪I_i)`.  Monotonicity is checked by all one-bit deletions and
all `8,386,560` unordered pairs of the 4096 masks are checked exactly for
submodularity.  Thus the Shannon-only relaxation admits value `5/2`.

## Exact non-Shannon lower bound: 28/11

For an arbitrary deterministic zero-error `t`-block code let `Y` be the
broadcast and define the conditional entropy profile
`T(E) = H(Y | W_{E^c})` (normalized `H(W_i)=t`; the certificate below uses
`t=1` and scales linearly).  Basic operational identities/inequalities:

- Decoder equality: `T(E∪{k}) - T(E) = t` for every `E ⊆ I_k` (receiver `k`
  decodes `W_k` from `Y` and its side info; conditioning on all messages outside
  `E∪{k}` still determines `W_k`).
- `T` is monotone and submodular (translation of entropy monotonicity and
  submodularity using source independence `h(W_A)=|A|t`).
- For an alignment pair `{i,j} ⊆ I_k`, `H(Y)-T({i,j}) >= t` follows from Fano
  separation: `T({i,j}) = T({i,j,k})-t <= H(Y)-t`.
- Zhang–Yeung inequality (classical theorem, 4 groups):
  `3H(A,C)+3H(A,D)+3H(C,D)+H(B,C)+H(B,D) >= 2H(C)+2H(D)+H(A,B)+H(A)+H(B,C,D)+4H(A,C,D)`.
  Applying it to the two assignments `(A,B,C,D)` with
  `A=(Y,W^c_{2,4,5})`, `B=(Y,W^c_{2,3,5})`, `C=(Y,W^c_{2,3,4})`, `D=(Y,W^c_{3,4,5})`
  and swapping `A,B` gives two conditional inequalities (`zy_original`,
  `zy_switched_AB`).

An exact rational/nonnegative linear combination in `core.py` builds:

- `P22: T({2,3,4})+T({3,4,5}) >= 6 - 2H(Y) + T({2,3}) + T({4,5})` (Shannon only),
- `P29: 7H(Y)-16 + 3T({4,5})+T({2,3}) >= 2T({2,3,4})+2T({3,4,5})` (ZY + bounds),
- `P30: 7H(Y)-16 + T({4,5})+3T({2,3}) >= 2T({2,3,4})+2T({3,4,5})` (swapped ZY),
- `(P29+P30)/2 + 2 P22` simplifies exactly to `11H(Y)-28 >= 0`.

The certifier records every base inequality/equality atom, nonnegative
inequality weights, exact expression equality to `11*T(all)-28`, and zero
leftover variables.  Scaling gives `11 H(Y) >= 28 t` for every `t`; hence
`C_t/t >= 28/11` and `C_infty >= 28/11`.  No asymptotic claim comes from a
finite-block failure.

## Explicit operational code and asymptotic upper bound

The message cliques `{6,7,8,9,10}`, `{1,2,9,10,11}`, `{3,4,5}` cover all 11
messages and every receiver knows all other messages in its clique.  Broadcast
the three XORs; total 3 bits per copy.  Exhaustive verification over all 2048
states confirms all 11 decoders and 8 broadcast classes (uniform fiber 256).
Repeating the code blockwise gives `C_t <= 3t`, so `C_infty <= 3`.
Therefore `28/11 = 2.54545... <= C_infty <= 3`, while the best Shannon
relaxation value is `5/2 = 2.5`; the strict surviving gap over every Shannon
combination is `28/11 - 5/2 = 1/22`.

The Sun–Jafar source reports a linear-code value `13/5` via Ingleton.  The
pinned Mathlib-backed Lean module `Round23Linear.lean` proves the unconditional
matching linear lower bound `13t <= 5H` for every feasible linear t-block
realization; the paper's explicit linear upper construction is not independently
verified in the Python lanes, and our explicit general operational upper bound
remains the 3-bit clique code.  Exact `C_infty` over arbitrary deterministic
codes therefore remains open between `28/11` and `3` (with the proved linear
subclass lower bound `13/5`); no priority or exact-capacity claim is made.
