# Independent audit of the Round-23 Shannon-surviving separation

This lane reimplements the 11-message instance and all exact checks from
scratch without importing any sibling lane code:

- Rechecks the Sun–Jafar T-polymatroid monotonicity/submodularity over all 2048
  message subsets and decoder differences `T(I_i∪{i})-T(I_i)=2/5`.
- Rebuilds the 4096-mask 12-variable entropy vector `h(W_A)=10|A|`,
  `h(Y,W_A)=10|A|+25T(A^c)`, checks one-bit monotonicity, all 8,386,560
  unordered submodularity pairs with exact integers, source independence,
  `h(Y,W_all)=110`, and all 11 decoder equalities; `h(Y)/h(W_i)=25/10=5/2`.
- Independently builds the conditional entropy `T(E)=H(Y|W_{E^c})` proof
  arithmetic, reconstructs the two Zhang–Yeung conditional inequalities and the
  exact linear combination including all Shannon submodularity/monotonicity and
  decoder equalities, and verifies the resulting expression is exactly
  `11*T(all)-28` (scaled source entropy 1) with all inequality weights
  nonnegative.
- Exhaustively verifies the 3-bit clique-cover XOR broadcast over all 2048
  states, 8 classes, uniform fiber 256, all 11 decoder checks; confirms
  `C_infty <= 3` by block repetition and `C_infty >= 28/11 > 5/2` with exact gap
  `28/11 - 5/2 = 1/22`.

Audit assumptions/limitations: Zhang–Yeung inequality validity is taken as the
classical cited theorem (verified source record); exact `C_infty` of the
instance is not claimed beyond `[28/11,3]`. No hidden candidate or finite-block
asymptotic inference is used.
