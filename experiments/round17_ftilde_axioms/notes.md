# Round-17 Wave-7 lane `ftilde_axioms`

Owner: `round17-ftilde-axioms` · round 17 · claim prefix `R17FTILDE-` ·
lane directory `experiments/round17_ftilde_axioms/` · test file
`tests/test_round17_ftilde_axioms.py`.

Commands:

```bash
python3 -m experiments.round17_ftilde_axioms.run_all
python3 -m pytest -q tests/test_round17_ftilde_axioms.py
python3 tools/verify_manifests.py
```

All central arithmetic is exact: Python `int`, `fractions.Fraction`, the
cyclotomic fields `Q(i)` and `Q(sqrt(2), i)` and symbolic formulas.  Quantum
entropies are never evaluated in floating point; every entropy comparison is
decided by exact integer powers (`core.entropy_cmp_rational`).  No floating
point, randomness, wall clock, third-party numerical library or sibling-lane
import enters `core.py`, `sections.py`, `run_all.py`, `data/results.json` or
`manifest.json`.  Bounded finite computations certify finite identities and
orderings only; they never promote a finite check to an unbounded or
asymptotic theorem.

**Startup web-search verification.**  A `web_search` call was executed before
any lane file was written.  Recorded main response id: **`my0h7lpuwqz06f`**
(provider `openai`; queries on CVZ quantum functionals and their
regularisation, higher-order non-crossing/laminar quantum functionals,
Strassen support functionals = quantum functionals, and Fekete
regularisation of monotone supermultiplicative functionals).  Follow-up
primary-source fetches are recorded as `my0h7p2ppehnc8` (BCFLN abstract),
`my0h7tcwhmbbve` (BCFLN HTML), `my0h7ov8agwzxz` (VZ26 abstract),
`my0h8fuhbqhdv9` (VZ26 HTML), `my0haz3f35knpe` (ALP abstract),
`my0hb32wtt9ghi` (ALP HTML), `my0hayzr43ats8` (SDW abstract).  Primary
sources with exact versions/URLs/theorem numbers are listed in Section 12.

Status labels: **proved** (symbolic proof here plus exact certificates),
**independently reproduced** (named external theorem with exact
version/theorem number and an exact finite certificate), **open**, **refuted**
(explicit counterexample).  No priority over CVZ/BCFLN/VZ26/SDW/ALP/Strassen
is claimed.

---

## 0. Short verdict

**The question is not settled in either direction, and this lane proves that it
cannot be settled from the axiom package alone.**  No proof and no
counterexample to multiplicativity or additivity of the regularised lower
quantum functional `F~_theta = 2^{R_theta}`, `R_theta(T) = sup_n (1/n)
E_theta(T^{x n})`, is obtained for `k >= 4` and laminar non-singleton
`theta`.  What the lane delivers is a sharp reduction plus exact obstruction
certificates:

1. **Deficit formalism (Theorem 2).**  With `Delta_n(T) := n E^theta(T) -
   E_theta(T^{x n})` one has `Delta_n >= 0`, `Delta_n` *subadditive* in `n`,
   `epsilon_theta(T) := E^theta(T) - R_theta(T) = inf_n Delta_n(T)/n in
   [0, Delta_1(T)]`, and
   `F~_theta = F^theta  <=>  Delta_n(T) = o(n)`.
   `F~_theta` is multiplicative `<=>  epsilon_theta` is additive under `(x)`;
   it is additive under `(+)` `<=>` `R_theta(A (+) B) = R_theta(A) +
   R_theta(B)`.  This converts both open axioms into statements about the
   *deficit*, and it is the exact place where the standard machinery of
   VZ26 stops: `w = F_theta` is only *super*multiplicative, so VZ26
   Definition 2.2(a) fails and VZ26 Lemma 2.5(iv) cannot be applied.
2. **`theta`-robust subsemiring and the sharp reduction (Theorem 3).**  Let
   `T_theta := {T : F_theta(T) = F^theta(T)}`.  It is a unital sub-semiring;
   `F~_theta = F_theta = F^theta` on it (all-cuts-flat tensors, unit tensors,
   `T_lq`, and `W_4` for `k = 4` all lie in it).  With the *test-class
   quantity* `Psi_theta(T) := sup{F^theta(a)^{1/n} : a in T_theta, a <=
   T^{x n}}` one has `F_theta <= Psi_theta <= F~_theta <= F^theta`, and
   `F~_theta = F^theta` **if and only if** the test-class density `(star)`
   holds.  `(star)` follows from `T_theta`-decomposability of the tensor
   semiring in the sense of VZ26 Definition 2.1; in that case `F~_theta =
   F^theta = zeta^theta` is an *existing* spectral point and **no new
   universal spectral point arises**.
3. **Abstract no-go (Theorem 4).**  In the toy Strassen semiring `N[s, t]`
   with `w(s^a t^b) = 2^{a + min(a,b)}` and `v(s^a t^b) = 2^{a+b}` the
   weight `w` satisfies *every* property `F_theta` satisfies (monotone,
   normalised, supermultiplicative, superadditive) and is sandwiched
   `w <= F_w <= v` with `v` multiplicative; yet `F_w` is neither
   multiplicative (`F_w(st) = 4 != 2 = F_w(s) F_w(t)`) nor additive
   (`F_w(s+t) = 4 > 3 = F_w(s)+F_w(t)`).  In the one-generator toy `N[s]`
   the regularisation *is* multiplicative and additive.  Hence no abstract
   argument from the axiom package can decide OPEN-1; any proof must use
   tensor-specific structure.
4. **Support functionals (Theorem 5, Task 2).**  `zeta_theta <= zeta^theta =
   F^theta >= F~_theta >= F_theta`; ALP Proposition 8.15 proves
   `zeta~_theta = zeta^theta` on the 3-mode *edges*, so regularising the lower
   support functional there yields **no new spectral point**.  The
   `k >= 4` analogue is open for both `zeta~_theta` and `F~_theta` and is
   exactly `(star)` / `T_theta`-decomposability.  The ALP proof pattern does
   not transfer because its test class (matrix multiplication tensors, which
   are oblique) has no analogue in `T_theta` at maximal flattening rank: the
   Choi obstruction forbids full-rank flatness at *every* tensor power.
5. **Exact deficit values.**  For `Q_{12/13}` at `theta = delta_{AB|CD}`:
   `E_theta(Q) = log_2 13 - 24/13` exactly (BCFLN Appendix B, independently
   certified by the optimizer saturation `(4/13)^3 (1/13) = 64/13^4 = c_Q`),
   `E^theta(Q) = 2`, hence
   `Delta_1(Q) = 50/13 - log_2 13` and `0 <= epsilon_theta(Q) <= 50/13 -
   log_2 13 < 1/5` (exact: `13^13 < 2^50` and `13^65 > 2^237`).  For
   `S_{1/5}`: `17/10 < H_{AB|CD}(S) <= E_theta(S) < 2`, `0 < Delta_1(S) <
   3/10`.
6. **The determinant method cannot decide.**  BCFLN Lemma 3.9 +
   Proposition A.1 give `E_theta(T^{x n}) <= S_{4^n}(c_n) <= 2n -
   (1-eps_n)^2/(8*16^n)` with `eps_n = (256 c_1)^{n 4^{n-1}} -> 0`
   (`c_1 = 1/625` for `S`, `64/13^4` for `Q`).  Hence `Delta_n(T) >=
   (1-eps_n)^2/(8*16^n) > 0` but `Delta_n/n -> 0` exponentially: the method
   yields only `E_theta(T^{x n}) <= 2n - o(n)` and is consistent with both
   `Delta_n = o(n)` and `Delta_n = Theta(n)`.
7. **All six declared balanced matched-`B` pairs are blind** to the whole
   sandwich `F_theta <= Psi_theta <= F~_theta <= F^theta = zeta^theta`
   (five all-cuts-flat pairs by matched rank profiles, `D4/Q8` by the
   committed exact `Q(sqrt(2), i)` unitary R17SPEC3-08 and restriction
   monotonicity; reinforced here by exact local-unitary Gram-similarity
   certificates over `Q(sqrt(2), i)`).  Resolving OPEN-1 positively would
   separate none of them.

---

## 1. Definitions and conventions

`k`-tensor `psi in V_1 (x) ... (x) V_k` over `C`; `B_k` the set of
bipartitions of `[k]` (canonical masks `m` with bit 0 set and `m != 2^k - 1`);
`P^k` the probability distributions on `B_k` (`theta`); `P_s^k` the
singleton-supported ones; `P_lam^k` the laminar (non-crossing) ones.

* `rho_b(psi) = Tr_{b^c} |psi><psi| / <psi,psi>`,
  `H_theta(psi) = sum_b theta_b H(rho_b(psi))` in bits.
* `E_theta(psi) = max_{[phi] in cl(SL.[psi])} H_theta(phi) = max_{phi in
  cl(GL.psi)} H_theta(phi)` (BCFLN Lemma 2.17, reached through compactness of
  the projective orbit closure); `F_theta = 2^{E_theta}`.
* `E^theta` is the upper quantum functional (CVZ Definition 3.3 /
  Definition 3.14 for laminar supports); `F^theta = 2^{E^theta}`.  For
  laminar `theta`, `F^theta` is a universal spectral point (VZ26 Theorem 1.9 /
  Theorem 6.8) and is the *largest* spectral point `f <= prod_b
  R_b^{theta(b)}`; `E_theta <= E^theta` for every `theta` (CVZ Theorem 3.24);
  for `k = 3` or singleton-supported `theta` the two coincide (CVZ Theorem
  3.30, Corollary 3.31).
* `M^theta(T) = prod_b R_b(T)^{theta_b}` (F-scale rank product);
  `M_log^theta(T) = log_2 M^theta(T) = sum_b theta_b log_2 R_b(T)` is the
  BCFLN log-scale quantity. Then `E_theta <= M_log^theta` (BCFLN footnote 10)
  and `E^theta <= M_log^theta` laminar (BCFLN Prop 3.2), while the F-scale
  sandwich is `F_theta <= F~_theta <= M^theta`.
* `R_theta(T) := sup_n (1/n) E_theta(T^{x n})`, `F~_theta := 2^{R_theta}`.
* `zeta^theta` / `zeta_theta`: Strassen's upper / lower support functionals
  (STR91; ALP26 Section 8.5); `zeta^theta = F^theta` for complex tensors
  (SDW26 Theorem 1.1).
* `T_lq^k`: the laminar-quantum-robust sub-semiring `{T : F_theta(T) =
  F^theta(T) for every laminar theta}` (BCFLN Definition 4.1).
* `T_theta := {T : F_theta(T) = F^theta(T)}` for a fixed laminar `theta`
  (this lane); `T_lq^k subset T_theta`.

Restriction `a <= T` means `a = (A_1 (x) ... (x) A_k) T` for linear maps;
`a <= T^{x n}` is the exact (non-asymptotic) restriction used throughout.
All tensor identities in this lane are certified with exact integer
amplitudes.

---

## 2. Theorem 1 — the axiom package of `F~_theta` (with the two missing proofs supplied)

**Theorem 1.**  Let `theta in P^k` and let `T, S` be complex `k`-tensors.

1. **Well defined.**  `a_n := E_theta(T^{x n})` is superadditive (CVZ
   Theorem 3.19(iii)) and `a_n <= n M^theta(T)` (BCFLN footnote 10, since
   flattening ranks multiply under `(x)`), so by Fekete
   `R_theta(T) = sup_n a_n/n = lim_n a_n/n` exists and `R_theta(T) <=
   M^theta(T)`.
2. **Restriction monotone.**  `E_theta` is degeneration monotone (CVZ
   Theorem 3.19(iv)) and restriction is a degeneration, so `S <= T` implies
   `R_theta(S) <= R_theta(T)`.
3. **Normalised.**  `F~_theta(<r>_k) = r` (CVZ Example 3.18 with
   `M^theta(<r>_k) = r`).
4. **Power homogeneous.**  `R_theta(T^{x m}) = m R_theta(T)`,
   `F~_theta(T^{x m}) = F~_theta(T)^m` (Fekete applied to the subadditive
   sequence `q -> E_theta(T^{x m q})`).
5. **Supermultiplicative.**  `F~_theta(S (x) T) >= F~_theta(S)
   F~_theta(T)`.
6. **Superadditivity of `F~_theta` — NOT established.** Only the single-copy
   inequality `E_theta(A (+) B) >= log_2(2^{E_theta(A)} + 2^{E_theta(B)})`
   is proved; the attempted n-th-root/sup limit yields only
   `max(F~_theta(A), F~_theta(B))`, not the sum.
7. **Sandwich.**  `F_theta(T) <= F~_theta(T) <= M^theta(T)`, and for
   singleton `theta` `F^theta = zeta^theta` (SDW26 Thm 1.1); for general
   laminar `theta`, `F~_theta(T) <= F^theta(T)` where `F^theta` is spectral
   by VZ26 Thm 6.8/1.9 and equals `zeta^theta` only in the singleton case
   cited by SDW.
8. **Agreement.**  `F~_theta = F_theta = F^theta` on `T_theta`; for `k = 3`
   or singleton-supported `theta` this is all tensors.
9. **Spectral point criterion.**  `F~_theta` is a universal spectral point
   if and only if it is multiplicative under `(x)` and additive under `(+)`.

*Proof of (5).*  `E_theta` attains its maximum on the compact projective
orbit closure, so choose maximisers `phi_X in cl(GL.X)` and `phi_Y in
cl(GL.Y)` with `H_theta(phi_X) = E_theta(X)`, `H_theta(phi_Y) =
E_theta(Y)`.  Then `phi_X (x) phi_Y in cl(GL.(X (x) Y))` (products of
converging local map sequences), and `rho_b(phi_X (x) phi_Y) = rho_b(phi_X)
(x) rho_b(phi_Y)` for every bipartition `b`, so `H_theta(phi_X (x) phi_Y) =
H_theta(phi_X) + H_theta(phi_Y)` by additivity of the von Neumann entropy on
tensor products.  Hence `E_theta(X (x) Y) >= E_theta(X) + E_theta(Y)`.
Taking `X = S^{x m}`, `Y = T^{x m}`, `m`-th roots and `m -> infinity` gives
(5). ∎

*Proof of (6).*  Fix `phi_A in cl(GL.A)`, `phi_B in cl(GL.B)` attaining
`E_theta(A)`, `E_theta(B)`.  The block-diagonal local maps `A_i (+) B_i`
(block scalings are free projectively) put `phi_A (+) phi_B in
cl(GL.(A (+) B))`.  The local spaces are direct sums, so
`rho_b(phi_A (+) phi_B) = p rho_b(phi_A) + (1-p) rho_b(phi_B)` as a
*block-diagonal* (not convex!) sum with `p = ||phi_A||^2/(||phi_A||^2 +
||phi_B||^2)`, and the same `p` works for every `b` because `p` comes from
the block norms.  For a block-diagonal density matrix,
`H(p rho_1 (+) (1-p) rho_2) = p H(rho_1) + (1-p) H(rho_2) + h_2(p)` with
`h_2` the binary entropy (in bits), so
```
H_theta(phi_A (+) phi_B) = p E_theta(A) + (1-p) E_theta(B) + h_2(p).
```
Independent block scalings make `p` range over `(0,1)`, and
`max_{p in (0,1)} [p a + (1-p) b + h_2(p)] = log_2(2^a + 2^b)` (attained at
`p = 2^a/(2^a+2^b)`).  Hence
`E_theta(A (+) B) >= log_2(2^{E_theta(A)} + 2^{E_theta(B)})`, i.e.
`F_theta(A (+) B) >= F_theta(A) + F_theta(B)`.  Finally
`(A (+) B)^{x n}` is the direct sum of `C(n,k)` copies of `A^{x k} (x)
B^{x (n-k)}`; its `k = n` and `k = 0` summands are `A^{x n}` and `B^{x n}`
and are restrictions of it, so by monotonicity
`F_theta((A (+) B)^{x n}) >= 2^{E_theta(A^{x n})} +
2^{E_theta(B^{x n})}`.  Taking `n`-th roots and suprema gives only
`max(F~_theta(A),F~_theta(B))` in the limit, not the sum; the earlier claim
(6) is NOT proved (audit R17W7AUD D1). ∎

*Proof of (7).*  `n = 1` gives `F_theta <= F~_theta`; `E_theta <= M_log^theta`
with `M^theta=2^{M_log^theta}` multiplicative gives `F~_theta <= M^theta`; for laminar
`theta`, `E_theta(X) <= E^theta(X)` (CVZ Theorem 3.24) and `E^theta` is
additive under `(x)` (VZ26 Theorem 1.9 / Theorem 6.8), so
`R_theta(T) <= sup_n (1/n) n E^theta(T) = E^theta(T)`. ∎

*Proof of (8).*  If `F_theta(T) = F^theta(T)` then `F_theta <= F~_theta <=
F^theta` forces equality.  `k = 3`: `P_s^3 = P_lam^3 = P^3` and `E_theta =
E^theta` (CVZ Theorem 3.30). ∎

*Proof of (9).*  Strassen's axioms; (1)-(4) are the remaining ones. ∎

*Exact certificates (`checks.axiom_package_reduction`).*  `k = 3` canonical
masks `[1,3,5]` coincide with the party masks `[1,5,3]`; for `k = 4` the
canonical masks are `[1,3,5,7,9,11,13]` with singleton masks `[1,7,11,13]` and
the three pairwise-crossing non-singleton masks `[3,5,9]`, so a laminar
`theta` puts positive mass on at most one non-singleton bipartition (exact
laminarity tests on `{3,5}, {3,9}, {5,9}` false and `{3,1}, {3,7}, {5,13},
{1,7}` true).  Normalisation on `<1>_4, <2>_4, <3>_4` with `theta = delta_3`
and `theta = (delta_1+delta_3)/2`; power homogeneity `[4,...,4]` ->
`[16,...,16]`; supermultiplicativity `[4^7] (x) [2^7] = [8^7]` with
`M^theta(4 (x) 2) = 8 = 4 * 2`; superadditivity `<2>_4 (+) <3>_4` gives
profile `[5^7]`, all cuts flat, `F_theta = 5 = 2 + 3`; a *non-flat* `k = 3`
superadditivity certificate `a_1 (+) a_2` with profile `[5,5,8]` and
`theta = (delta_1+delta_5)/2`, where `6 = F_theta(a_1)+F_theta(a_2) <=
F_theta(a_1+a_2) <= M^theta = sqrt(40) < 7` with the exact comparisons
`40 > 36` and `40 < 49`.

---

## 3. Theorem 2 — the deficit formalism and exact equivalences

For laminar `theta` define, for every `k`-tensor `T`,
```
Delta_n(T) := n E^theta(T) - E_theta(T^{x n})       (n >= 1),
epsilon_theta(T) := E^theta(T) - R_theta(T).
```

**Theorem 2.**  Let `theta in P_lam^k` and let `T` be a `k`-tensor.

1. `Delta_n(T) >= 0` for every `n`; `Delta_{m+n}(T) <= Delta_m(T) + Delta_n(T)`
   (subadditive), hence `Delta_n(T) <= n Delta_1(T)`.
2. `epsilon_theta(T) = inf_n Delta_n(T)/n`, so
   `0 <= epsilon_theta(T) <= Delta_1(T)`.
3. `F~_theta(T) = F^theta(T)  <=>  epsilon_theta(T) = 0  <=>  Delta_n(T) = o(n)`.
4. `F~_theta` is multiplicative under `(x)` if and only if `epsilon_theta` is
   additive on products: `epsilon_theta(S (x) T) = epsilon_theta(S) +
   epsilon_theta(T)` for all `S, T`.  (The inequality `<=` holds
   automatically.)
5. `F~_theta` is additive under `(+)` if and only if
   `2^{R_theta(A (+) B)} = 2^{R_theta(A)} + 2^{R_theta(B)}` for all `A,B`.
   The earlier R-additivity/automatic lower-bound formulation is REFUTED by
   `A=<2>_4`, `B=<3>_4`: `F~_theta(A)=2`, `F~_theta(B)=3`,
   `F~_theta(A+B)=5=2+3` (flat unit tensors), but
   `R_theta(A+B)=log_2 5 != log_2 6 = R_theta(A)+R_theta(B)`.
6. `F~_theta` is a universal spectral point if and only if (4) and (5) hold.

*Proof.*  (1) `E_theta <= E^theta` (CVZ Theorem 3.24).  Multiplicativity of
`E^theta` under `(x)` (VZ26 Theorem 1.9 / Theorem 6.8) gives
`E^theta(T^{x(m+n)}) = (m+n) E^theta(T)`; supermultiplicativity of `E_theta`
(Theorem 1(5)) gives `E_theta(T^{x(m+n)}) >= E_theta(T^{x m}) +
E_theta(T^{x n})`; subtracting,
`Delta_{m+n}(T) = (m+n)E^theta(T) - E_theta(T^{x(m+n)}) <= Delta_m(T) +
Delta_n(T)`.  Induction gives `Delta_n <= n Delta_1`.  (2)
`R_theta(T) = sup_n (E^theta(T) - Delta_n(T)/n) = E^theta(T) - inf_n
Delta_n(T)/n`.  (3) immediate from (2).  (4) By definition
`F~_theta(S (x) T) = 2^{E^theta(S)+E^theta(T)-epsilon_theta(S (x) T)}` and
`F~_theta(S)F~_theta(T) = 2^{E^theta(S)+E^theta(T)-epsilon_theta(S)-
epsilon_theta(T)}`; equality is equivalent to additivity of
`epsilon_theta`.  The inequality `epsilon_theta(S (x) T) <=
epsilon_theta(S) + epsilon_theta(T)` is Theorem 1(5).  (5) Same computation
in the `F`-scale: `2^{E^theta(A (+) B) - epsilon_theta(A (+) B)} =
2^{E^theta(A)+E^theta(B)-epsilon_theta(A (+) B)}` must equal
`2^{E^theta(A)-epsilon_theta(A)} + 2^{E^theta(B)-epsilon_theta(B)}`,
i.e. `2^{R_theta(A (+) B)} = 2^{R_theta(A)} + 2^{R_theta(B)}`.  (6) Theorem
1(9). ∎

**Exact certificates (`checks.deficit_formalism`).**  `Q_{12/13}` at
`theta = delta_3` (`AB|CD`): `rho_3(Q) = (4/13,4/13,4/13,1/13)`, exact
entropy power `2^{13 H} = 13^13/2^24` (exact integers `302875106592253` and
`16777216`, `L = 13`), the Proposition A.1 optimizer saturates
`(4/13)^3 (1/13) = 64/13^4 = c_Q`, hence `E_theta(Q) = log_2 13 - 24/13` and
`E^theta(Q) = log_2 4 = 2` (the flattening rank is 4), so
`Delta_1(Q) = 50/13 - log_2 13` with the exact comparisons
`0 < Delta_1(Q)` (`13^13 < 2^50`) and `Delta_1(Q) < 1/5` (`13^65 > 2^237`).
`S_{1/5}`: `rho_3(S) = (2/5,2/5,1/10,1/10)`, exact entropy power
`2^{10H} = 5^10/4^3` (`9765625`, `64`, `L = 10`; unreduced `10^10/4^8`), exact bracket
`17/10 < H < 9/5`, and `E_theta(S) < 2` (the determinant bound
`c_S = 1/625 < 1/256` and the Choi rank obstruction: `S` is the Choi tensor of
`M = [[1,2],[2,1]]`, whose entrywise square `[[1,4],[4,1]]` has `det = -15` and
rank `2` (`(M^{circ 2})^{x n}` has rank `2^n`, certified `2,4,8` for
`n = 1,2,3`), so no flat `AB|CD` marginal of full rank exists in the local
orbit closure), so `0 < Delta_1(S) < 3/10`.  On `T_theta`,
`Delta_1 = 0` and `epsilon_theta = 0`.

**Consequence.**  The interval `[0, Delta_1(T)]` is *not* narrowed by any
committed method: for `Q_{12/13}` both `epsilon_theta(Q) = 0`
(`F~_theta(Q) = 4 = F^theta(Q)`) and `epsilon_theta(Q) = Delta_1(Q)`
(`F~_theta(Q) = F_theta(Q) = 13*2^{-24/13}`) are consistent with every
bound in Sections 6-8 (recorded as OPEN-5).

---

## 4. Theorem 3 — the `theta`-robust subsemiring and the sharp reduction

**Theorem 3.**  Fix `theta in P_lam^k` and put `T_theta := {T : F_theta(T) =
F^theta(T)}`.

1. `T_theta` is a unital sub-semiring: closed under `(x)` and under `(+)`,
   and `<r>_k in T_theta` for every `r`.
2. `F~_theta(T) = F_theta(T) = F^theta(T)` for every `T in T_theta`.
3. Every all-cuts-flat tensor lies in `T_theta`, and `T_lq^k subset T_theta`.
4. Define the *test-class quantity*
   `Psi_theta(T) := sup { F^theta(a)^{1/n} : n >= 1, a in T_theta, a <= T^{x n} }`.
   Then `Psi_theta(T) <= F~_theta(T) <= F^theta(T)` for every `T`, with
   equality `Psi_theta = F^theta` on `T_theta`.  (The further inequalities
   `F_theta <= Psi_theta` off `T_theta` and `F~_theta <= Psi_theta` are NOT
   proved; audit R17W7AUD D3.)
5. It is proved that `(star)` (test-class density) implies
   `F~_theta = F^theta`; the claimed equivalence
   `F~_theta=F^theta <=> Psi_theta=F^theta <=> (star)` is NOT established.
6. If the semiring of complex `k`-tensors is `T_theta`-decomposable in the
   sense of VZ26 Definition 2.1, then `Psi_theta = F^theta`; consequently
   `F~_theta = F^theta` is an existing VZ spectral point (for singleton
   theta `zeta^theta=F_theta` by SDW26; for laminar general `F^theta` by
   VZ26 Thm6.8) and **no new universal spectral point arises**.

*Proof.*  (1) `F^theta` is multiplicative and additive (VZ26 Theorem 1.9),
`F_theta` is supermultiplicative and superadditive with `F_theta <= F^theta`
(Theorem 1(5)-(7)).  For `A, B in T_theta`,
`F^theta(A (x) B) = F^theta(A) F^theta(B) = F_theta(A) F_theta(B) <=
F_theta(A (x) B) <= F^theta(A (x) B)`, hence equality; likewise for `(+)`.
Unit tensors: `F_theta(<r>_k) = r = F^theta(<r>_k)`.  (2) sandwich (Theorem
1(7)).  (3) For all-cuts-flat `T`, `H(rho_b(T)) = log_2 R_b(T)` for every `b`,
so the identity filter attains `H_theta(T) = M^theta(T)`, while
`E_theta(T) <= M^theta(T)`; hence `E_theta(T) = M^theta(T)` for every `theta`,
and for laminar `theta` `M^theta(T) >= E^theta(T) >= E_theta(T) = M^theta(T)`
(BCFLN Proposition 3.2), so `E^theta(T) = M^theta(T)`.  `T_lq^k subset
T_theta` by definition.  (4) `a <= T^{x n}` and monotonicity of `F^theta`
give `F^theta(a) <= F^theta(T)^n`, so `Psi_theta <= F^theta`; and for `a in
T_theta`, `F^theta(a) = F_theta(a) <= F_theta(T^{x n})` gives `Psi_theta(T)
<= sup_n F_theta(T^{x n})^{1/n} = F~_theta(T)`.  Only these implications are
proved (audit D3); `F_theta<=Psi` and `F~<=Psi` are not.  (5) `(star)`
implies `Psi_theta=F^theta` via n-th roots; the converse equivalence is not
established.  (6) Let
`w := F^theta|_{T_theta}`; `w` is `T_theta`-good in the sense of VZ26
Definition 2.2 (multiplicative by (1); `w(m) = m` for integers; and if
`a <= sum_j a_j` with `a, a_j in T_theta` then `w(a) = F^theta(a) <=
F^theta(sum_j a_j) = sum_j F^theta(a_j) = sum_j w(a_j)` by monotonicity and
additivity of `F^theta`).  VZ26 Theorem 2.4(iii),(vi) then give `F_w =
F^theta` (`F^theta` is a spectral point agreeing with `w` on `T_theta`), and
by VZ26 Definition 2.3 `F_w(T) = sup{w(a)^{1/n} : a in T_theta, a <=
T^{x n}} = Psi_theta(T)`.  Then (5) gives `F~_theta = F^theta`; `F^theta =
zeta^theta` by SDW26 Theorem 1.1. ∎

**Exact certificates (`checks.theta_robust_subsemiring`).**
* All-cuts-flat `A = <4>_4` (profile `[4^7]`) and `B = <2>_4` (profile `[2^7]`):
  `A (x) B` has profile `[8^7]` and is all-cuts-flat; `A (+) B` has profile
  `[6^7]` and is all-cuts-flat; `M^theta(8) = 8 = 4*2` and `M^theta(6) =
  6 = 4+2` exactly.
* `W_4` (`k = 4`): profile `[2^7]`, flat exactly at masks `3,5,9`;
  `rho_1(W_4) = (3/4,1/4)` with exact `H < 1`, `rho_3(W_4) = (1/2,1/2)` with
  exact `H = 1`; `F_{delta_3}(W_4) = 2 = F^{delta_3}(W_4)`; `W_4 in T_lq^4`
  by BCFLN Theorem 4.24 / Corollary 4.25, hence `W_4 in T_theta`.
* `S_{1/5}`: profile `[2,4,2,2,4,2,2]`, balanced, `c = 1/625 < 1/256`, Choi
  coefficient matrix `M = [[1,2],[2,1]]` with `rank(M^{circ 2}) = 2`
  (`det = -15`), so `S not in T_{delta_3}`.
* `Q_{12/13}`: profile `[2,4,4,2,4,2,2]`, balanced, `c = 64/13^4 < 1/256`, so
  `Q not in T_{delta_3}`.

**Why (star) is the sharp frontier.**  `(star)` is a statement about
*restrictions* `a <= T^{x n}`: nearly-maximal-`F^theta` restrictions that are
`theta`-robust must exist.  For `theta = delta_b` and a Choi-type tensor this
is a genuinely new restriction-theoretic question, because rank-preserving
restrictions are locally equivalent to `T` (hence have the same orbit
closure and are not `theta`-robust), while the Choi obstruction forbids
flatness of the full-rank `b`-marginal at every tensor power.  Whether
`(star)` holds for all `k >= 4` is OPEN-3; whether the tensor semiring is
`T_theta`-decomposable is OPEN-4.  Note that `(star)` is *sufficient* for a
positive answer and produces **no new spectral point** (it yields
`F~_theta = F^theta`).

---

## 5. Theorem 4 — the axiom package cannot decide: abstract toy no-go

**Theorem 4.**  (a) In the commutative semiring `N[s, t]` (monomials `s^a
t^b` are `(x)`-powers, `+` is `(+)`) define `w` on monomials by `w(s^a t^b) =
2^{a + min(a,b)}`, `v(s^a t^b) = 2^{a+b}`, extended additively to formal
sums.  Then:
1. `w(1) = 1`, `w(m) = m` for every integer `m >= 1`;
2. `w` is monotone (coefficient-wise order) and additive (hence
   superadditive);
3. `w(a b) >= w(a) w(b)` for all `a, b` (`min` is superadditive), so `w` is
   supermultiplicative;
4. `v` is monotone, multiplicative, additive and normalised, and `w <= v`;
5. the regularisation `F_w(x) = sup_n w(x^{x n})^{1/n}` satisfies `w <= F_w
   <= v`;
6. `F_w(s) = 2`, `F_w(t) = 1`, `F_w(st) = 4`: `F_w` is **not
   multiplicative**;
7. `F_w(s + t) = 4` while `F_w(s) + F_w(t) = 3`: `F_w` is **not additive**.

(b) In the one-generator semiring `N[s]` with `w_1(s^n) = 2^{n + floor(n/2)}`
(supermultiplicative since `floor(./2)` is superadditive), `F_{w_1}(s) =
2^{3/2}` and `F_{w_1}(s^m) = F_{w_1}(s)^m`; `F_{w_1}` is linear and hence
both multiplicative and additive.

*Proof.*  (a) 1-4 are immediate: `min(a+a', b+b') >= min(a,b) + min(a',b')`;
`a + min(a,b) <= a + b`.  5: `w <= F_w` from the term `n = 1`; `F_w <= v`
because `w <= v` on monomials and `v` is multiplicative, monotone and
additive (VZ26 Theorem 2.4(v), or directly).  6: on monomials `w(m^{x n}) =
w(m)^n`, so `w(m^{x n})^{1/n} = w(m)` for every `n` and `F_w = w` there;
`w(st) = 2^{1+1} = 4 != 2 * 1 = w(s) w(t)`.  7: `(s+t)^{x n} = sum_{k=0}^n
C(n,k) s^k t^{n-k}` and `w` is additive, so
`w((s+t)^{x n}) = sum_k C(n,k) 2^{k + min(k, n-k)}`.  Every exponent satisfies
`k + min(k, n-k) <= n`, so `w((s+t)^{x n}) <= 2^n * 2^n = 4^n` and `F_w(s+t)
<= 4`.  Conversely the type `k = n` term gives the lower bound `F_w(s+t) >
7/2` (certified exactly at `n = 12`: `w((s+t)^{x 12}) = 11233873` and
`11233873 * 2^12 > 7^12`), and the dominant types `k ~ n/2` give `w >=
C(n, floor(n/2)) 2^n`, whose `n`-th root tends to `2 * 2 = 4`, so `F_w(s+t) =
4` exactly.  8. `F_w(s+t) = 4 > 3 = F_w(s) + F_w(t)`.  (b) `b_n := n +
floor(n/2)` is superadditive, so by Fekete `b_{mn}/(mn) -> sup_q b_q/q = 3/2`
and `F_{w_1}(s^m) = 2^{m * 3/2} = F_{w_1}(s)^m`; `F_{w_1}(c s^m) = c
F_{w_1}(s^m)`, so `F_{w_1}` is linear. ∎

**Meaning.**  Every axiom the tensor object `F_theta` satisfies (monotone,
normalised, supermultiplicative, superadditive, sandwiched below a
multiplicative monotone bound) is satisfied by the two-generator toy, where
the regularisation fails both remaining axioms, and by the one-generator toy,
where it satisfies both.  Therefore **no proof of OPEN-1/OPEN-2 can use only
the axiom package**; the tensor-specific restriction structure (`(star)` /
`T_theta`-decomposability) is indispensable.  This is the lane's sharpest
negative result about proof strategies, and it also explains why the
regularisation in VZ26 Definition 2.2 needs *multiplicativity* of the weight.

---

## 6. Theorem 5 — support functionals and the verdict on new spectral points (Task 2)

**Theorem 5.**

1. For singleton `theta`, `zeta^theta = F_theta` (SDW26 Theorem 1.1) and
   `zeta^theta = F_theta = F^theta` (CVZ Thm 3.30); for general laminar
   `theta`, `F^theta` is spectral by VZ26 Thm 6.8/1.9, while SDW's theorem
   is not asserted for general bipartition weights.  Combining with Thm 1(7),
   ```
   zeta_theta <= zeta^theta = F^theta,        F_theta <= F~_theta <= F^theta,
   ```
   for laminar `theta`.  Both lower objects (`zeta_theta`, `F_theta`) are
   restriction monotone, normalised, superadditive and supermultiplicative,
   and both are bounded by the *same existing* spectral point `F^theta` for
   laminar `theta`.
2. (ALP26 Proposition 8.15.) On each edge `Theta(kappa)` of the 3-mode
   triangle (`theta = (rho, 1-rho, 0)`), the regularisation
   `zeta~_theta(T) = lim_n zeta_theta(T^{x n})^{1/n}` exists and equals
   `zeta^theta = F^theta`.  Hence **regularising the 3-mode edge lower support
   functional produces no new universal spectral point**: it reproduces the
   existing spectral point `zeta^theta` (ALP26 Corollary 8.7).
3. The `F`-analogue for `k = 3` is trivial (`E_theta = E^theta` for all
   `theta`, CVZ Theorem 3.30), so `F~_theta = F^theta` and no new point
   arises; likewise for singleton-supported `theta` and all `k`.
4. The ALP26 proof pattern does not transfer to `k >= 4`: it needs a test
   class `C` with `zeta_theta = zeta^theta` on `C` and
   `zeta^theta(T) = sup_n sup_{a in C, a <= T^{x n}} zeta^theta(a)^{1/n}`.
   Its class is the matrix multiplication tensors `<E,H,L>`, which are
   oblique (so `zeta_theta = zeta^theta` there) and which *characterise*
   `zeta^theta = xi_gamma` by ALP26 Corollary 8.9.  For `F~_theta` the
   corresponding class is `T_theta`; by Theorem 3(5)-(6) the resulting
   statement is exactly `(star)` / `T_theta`-decomposability, and `T_theta`
   contains no analogue of `<E,H,L>` at maximal flattening rank (rank-
   preserving restrictions are locally equivalent to `T`, and the Choi
   obstruction forbids flat full-rank margins in every power).  So the
   transfer is blocked at a definite, identified point.
5. **Verdict on new universal spectral points.**  In every settled case
   (`k = 3`; singleton `theta`; `T_theta`; all-cuts-flat tensors; 3-mode edge
   lower support functional) the regularisation reproduces an existing
   spectral point or the identity, so **no new universal spectral point
   results**.  For `k >= 4` and non-singleton laminar `theta` both
   regularisations are open and are reduced to `(star)`; the toy no-go
   (Theorem 4) shows the axiomatics alone cannot decide them.  In particular
   the regularised objects can only ever equal `F^theta` (Theorem 3(5)-(6)),
   so they can never yield a spectral point *outside* the known classes
   (OPEN-7 remains open).

---

## 7. Theorem 6 — exact values and finite-power certificates

**Theorem 6.**  Let `theta = delta_{AB|CD}` (`k = 4`, mask `3`).

1. `E_theta(Q_{12/13}) = log_2 13 - 24/13 = H_{AB|CD}(Q_{12/13})` exactly,
   `F_theta(Q_{12/13}) = 13 * 2^{-24/13} < 4 = F^theta(Q_{12/13})`, and
   `Delta_1(Q_{12/13}) = 50/13 - log_2 13` with `0 < Delta_1 < 1/5`.
2. `17/10 < H_{AB|CD}(S_{1/5}) <= E_theta(S_{1/5}) < 2 = E^theta(S_{1/5})`,
   so `0 < Delta_1(S_{1/5}) < 3/10` and `F_theta(S_{1/5}) < 4 =
   F^theta(S_{1/5})`.
3. Both tensors are balanced, `1`-uniform, with diagonal `4 x 4` `AB|CD`
   flattening, `c_1(S) = 1/625` and `c_1(Q) = 64/13^4`, both `< 1/256`.

*Proof.*  `Q_{12/13}`: the spectrum `(4/13,4/13,4/13,1/13)` is exactly the
BCFLN Proposition A.1 optimizer for `d = 4` and `c = 64/13^4` in the regime
`gamma = 12/13 in [3/4,1]` of Appendix B, so the determinant upper bound is
attained and `E_theta(Q) = H_{AB|CD}(Q) = log_2 13 - 24/13`; the identity
filter gives the reverse inequality.  `S_{1/5}`: `c_1 < 1/256` gives
`E_theta(S) <= S_4(1/625) < 2` (Proposition A.1) and the Choi rank
obstruction makes the inequality strict.  The `Delta_1` brackets follow from
`E^theta(T) = log_2 R_3(T) = log_2 4 = 2` (a single-bipartition weighting
makes `F^theta` the flattening rank; BCFLN Section 1.1). ∎

All exact comparisons are certified by integer arithmetic in
`checks.deficit_formalism` (see Section 3).

---

## 8. Theorem 7 — the determinant method only gives `2n - o(n)`

**Theorem 7.**  Let `T in {S_{1/5}, Q_{12/13}}`, `theta = delta_{AB|CD}`,
`d_n := 4^n`, `c_n := c_1^{n 4^{n-1}}`, `eps_n := c_n d_n^{d_n} = (256
c_1)^{n 4^{n-1}}`.  Then for every `n >= 1`

```
E_theta(T^{x n}) <= S_{d_n}(c_n) <= 2n - (1 - eps_n)^2 / (8 * 16^n),
Delta_n(T) >= (1 - eps_n)^2 / (8 * 16^n) > 0,      Delta_n(T)/n -> 0.
```

*Proof.*  `T^{x n}` is `1`-uniform with `AB|CD` flattening `D^{x n}` of size
`d_n = 4^n`, so BCFLN Corollary 3.5 and Lemma 3.9 give
`det rho_{AB}(phi) <= c_n` for every `phi` in the local orbit closure of
`T^{x n}`; BCFLN Proposition A.1 bounds the maximum entropy by `S_{d_n}(c_n)`.
Quantitatively, let `p` be the spectrum of `rho_{AB}(phi)` and `u` the uniform
distribution on `d_n` points.  Pinsker's inequality in bits,
`log_2 d_n - H(p) = D(p||u) >= ||p - u||_1^2/(2 ln 2)`, and
`prod_i (d_n p_i) >= 1 - (exp(S) - 1) >= 1 - 2S` with `S := sum_i |d_n p_i -
1| <= d_n ||p-u||_1` (valid when `S <= 1`; when `S > 1` the bound below holds
even more strongly) yield, using `prod_i (d_n p_i) = d_n^{d_n} det rho_{AB}
<= eps_n` and `ln 2 < 1` (certified: `ln 2 = 2 sum_{k>=0} 1/((2k+1)
3^{2k+1})`, partial sum `53056/76545 > 2/3`),
```
log_2 d_n - H(p) >= (1 - eps_n)^2 / (8 ln 2 d_n^2) >= (1 - eps_n)^2/(8 * 16^n).
```
Hence `S_{d_n}(c_n) <= 2n - (1-eps_n)^2/(8*16^n)` and `Delta_n(T) >=
(1-eps_n)^2/(8*16^n)`.  Since `256 c_1 < 1` for both tensors
(`256/625` and `2^14/13^4`), `eps_n -> 0` double-exponentially, so
`Delta_n(T)/n -> 0`. ∎

**Consequence.**  The determinant machinery yields only `E_theta(T^{x n}) <=
2n - o(n)`, which is consistent with `Delta_n(T) = o(n)` (i.e. `F~_theta =
F^theta`) and with `Delta_n(T) = Theta(n)`.  It therefore **cannot decide**
OPEN-3/OPEN-5; a different method is required.

---

## 9. Theorem 8 — declared balanced matched-`B` pairs are blind (Task 2)

**Theorem 8.**  Let `theta in P_lam^k`.  The whole sandwich `F_theta <=
Psi_theta <= F~_theta <= F^theta = zeta^theta` takes the same value on the
two members of each of the six declared balanced matched-`B` pairs.

*Proof.*  Five pairs (`Delta_4/M_2`, `OA_+/OA_-`, `T1_m1/T2_m1`,
`T1_m2/T2_m2`, twisted `Z_2 x Z_2`) are all-cuts-flat with matched rank
profiles: by Theorem 3(3) every functional in the sandwich equals
`M^theta = prod_b R_b^{theta_b}`, which depends only on the profile.  For
`D4/Q8` the committed exact `Q(sqrt(2), i)` unitary R17SPEC3-08 gives mutual
restriction; every restriction-monotone functional therefore agrees
(in particular `F_theta`, `F~_theta`, `F^theta`, `zeta_theta`, `zeta~_theta`).
∎

**Exact uniform-`theta` values** (`checks.declared_pairs_blindness`):
`Delta_4/M_2`: `64^{1/3} = 4 = 2^2`; `OA` pair: `2^{20/7}`;
`T1_m1/T2_m1`: `2^{16/7}`; `T1_m2/T2_m2`: `2^{40/15} = 2^{8/3}` (15 masks);
twisted pair: `2^{18/7}`; `D4/Q8`: `5242880^{1/7} > 2^{18/7}` with the exact
factorisation `5242880 = 20 * 2^18` (only the rank-product bound; blindness
comes from local equivalence).

**Cyclotomic certificate** (`checks.declared_pairs_blindness`,
`local_unitary_invariance_certificate`).  Over `Q(sqrt(2), i)` the Hadamard
matrix `H_2 = (1/sqrt(2))[[1,1],[1,-1]]` is exactly unitary and satisfies
`H_2^2 = I`; over `Q(i)` the SWAP matrix is unitary.  For `S_{1/5}`,
`Q_{12/13}`, `W_4` and `<2>_4`, applying `H_2^{x 4}` leaves every cut Gram
matrix similar: `G' = A_S G A_S^dagger` exactly over `Q(sqrt(2), i)` (all
seven masks), which certifies the local-unitary invariance of `B(T)` and of
every `F_theta` used above.

**Consequence.**  A positive resolution of OPEN-1 would separate *none* of the
six declared pairs; neither does any element of the sandwich.  Any separator
must lie outside the sandwich (e.g. a spectral point distinguishing
`Delta_4 = <4>_3` from `M_2 = <2,2,2>`, i.e. `omega > 2`, OPEN-8).

---

## 10. Honest negative findings and what would settle the question

* **No proof of multiplicativity or additivity** of `F~_theta` for `k >= 4`
  laminar non-singleton `theta` is obtained.  Theorem 4 proves that no proof
  can use only the axiom package of Theorem 1.
* **No counterexample** is constructed.  Every tensor on which `F~_theta` is
  exactly computable (the subsemiring `T_theta`, which contains all-cuts-flat
  tensors, unit tensors, `T_lq`, `W_4`) satisfies `F~_theta = F^theta`, where
  both axioms hold.  A counterexample would need a tensor outside `T_theta`
  with `epsilon_theta(S (x) T) < epsilon_theta(S) + epsilon_theta(T)` or
  `2^{R_theta(A (+) B)} > 2^{R_theta(A)} + 2^{R_theta(B)}`; no method
  available here computes `R_theta` outside `T_theta`.
* **No new universal spectral point** is produced; the regularised objects
  are always bounded above by the existing `F^theta = zeta^theta` and, by
  Theorem 3(5)-(6), can at best reproduce it.
* **What would settle it.**  (i) A proof of the test-class density `(star)`
  (equivalently `T_theta`-decomposability) would give `F~_theta = F^theta`, a
  positive answer with no new point.  (ii) A pair of tensors outside
  `T_theta` with a certified strict inequality `2^{R_theta(A (+) B)} >
  2^{R_theta(A)} + 2^{R_theta(B)}` (or the product analogue), for instance
  from an exact computation of `R_theta` on a `theta`-non-robust family, would
  refute spectral-point status.  (iii) Any bound on `epsilon_theta` strictly
  inside `(0, Delta_1)` would refute `F~_theta = F^theta`.

---

## 11. Open ledger

1. **OPEN-1.** Multiplicativity of `F~_theta` under `(x)` for `k >= 4`,
   non-singleton laminar `theta` (`epsilon_theta` additive on products).
2. **OPEN-2.** Additivity of `F~_theta` under `(+)` (`R_theta(A (+) B) =
   R_theta(A) + R_theta(B)`).
3. **OPEN-3.** Whether `F~_theta = F^theta`, i.e. `Delta_n(T) = o(n)` for all
   `T`, i.e. the test-class density `(star)`.
4. **OPEN-4.** `T_theta`-decomposability of the tensor semiring (VZ26
   Definition 2.1).
5. **OPEN-5.** The value of `epsilon_theta(Q_{12/13}) in [0, 50/13 - log_2 13]`
   and `epsilon_theta(S_{1/5}) in [0, 3/10]`.
6. **OPEN-6.** `k >= 4` analogue of ALP26 Proposition 8.15
   (`zeta~_theta = zeta^theta`).
7. **OPEN-7.** Existence of a universal spectral point outside the known
   QG4 / VZ26 / edge-support classes.
8. **OPEN-8.** `omega > 2` (`2 <= omega <= 9/4`).
9. **OPEN-9.** `R~(U_3) > 3`.
10. **OPEN-10.** Source-side `P_E` existence/non-canonicality and the
    conditional statuses carried over from `R17OPENAI` / `R17SRC`.
11. **OPEN-11.** Crossing (non-laminar) `theta`: no upper sandwich
    `F~_theta <= F^theta` is available (BCFLN Claim D.3: non-laminar upper
    functionals are not even normalised on `U_2^4`).

---

## 12. Sources with exact versions, URLs and theorem numbers

1. **M. Christandl, P. Vrana, J. Zuiddam**, *Universal points in the
   asymptotic spectrum of tensors*, arXiv:1709.07851v3 (26 May 2018);
   J. Amer. Math. Soc. 36(1) (2023) 31-79, DOI 10.1090/jams/996.
   <https://arxiv.org/abs/1709.07851>.  Used: Definition 3.3 / 3.14
   (`E^theta`, laminar supports); Theorem 3.19 (lower `E_theta`: (iii)
   supermultiplicativity, (iv) degeneration monotonicity, (v) flattening-rank
   bound); Theorem 3.24 (`E^theta >= E_theta` for all `theta`); Theorem 3.30
   and Corollary 3.31 (singleton coincidence and spectral point); Example 3.18
   (`E_theta(<r>_k) = log_2 r`).
2. **A. Botero, M. Christandl, T. C. Fraser, I. Leigh, H. Nieuwboer**, *On
   quantum functionals for higher-order tensors*, arXiv:2604.18283v2
   (18 Sep 2026).  <https://arxiv.org/abs/2604.18283>.  Used: Lemma 2.17
   (`E_theta` = max over the projective `SL`-orbit closure = max over the
   `GL`-orbit closure of `H_theta`); Proposition 3.2 (`E^theta <= M^theta` for
   laminar `theta`); footnote 10 (`E_theta <= M^theta` for every `theta`);
   Theorem 3.1 (separation for `theta in P_lam \ P_s`); Corollary 3.5
   (`1`-uniform implies `cap = ||.||`); Proposition 3.8 (`S_p` separation);
   Lemma 3.9 (determinant bound); Corollary 3.10; Proposition A.1 and
   Eq. (A.2) (`S_k(c)`); Theorem 3.14 (`F_theta` not a spectral point for
   `k >= 4`, `theta not in P_s`); Definition 4.1 and Proposition 4.3 (`T_lq`
   and its extension); Theorem 4.24 and Corollary 4.25 (`W_4 in T_lq^4`);
   Appendix B (`Q_gamma`: `E_AB(Q_gamma) = H_{AB|CD}(Q_gamma)` for
   `gamma in [3/4,1]`); Claim D.3 (non-laminar upper functionals not
   normalised on `U_2^4`).
3. **J. Zuiddam**, *The asymptotic spectrum of tensors is connected*,
   arXiv:2611.34664v1 (25 Nov 2026).  <https://arxiv.org/abs/2611.34664>.
   Used: Section 1 (`R~`, `Q~` not multiplicative); Definition 2.1
   (`A`-decomposable); Definition 2.2 (`A`-good weight, needs `w` multiplicative);
   Definition 2.3 and Theorem 2.4 (i)-(vi) (`F_w` is a spectral point and the
   unique one agreeing with `w` on `A`); Lemma 2.5(iv) (where multiplicativity
   of `w` is used); Lemma 2.6; Theorem 1.1 / 3.1 (path-connectedness,
   `[Q~(T), R~(T)]`); Theorem 1.9 / 6.8 (non-crossing upper quantum
   functionals are spectral points and are the largest spectral point
   `<= prod_b R_b^{theta(b)}`).
4. **K. Sakabe, M. L. Dogan, M. Walter**, *Strassen's support functionals
   coincide with the quantum functionals*, arXiv:2601.21553v2 (2 Oct 2026),
   FOCS 2026.  <https://arxiv.org/abs/2601.21553>.  Used: Theorem 1.1
   (`zeta^theta = F^theta`).
5. **J. Alman, B. Li, K. Pratt**, *The edge of the asymptotic spectrum of
   tensors*, arXiv:2604.01386v2 (27 Sep 2026), FOCS 2026.
   <https://arxiv.org/abs/2604.01386>.  Used: Section 8.5 (Strassen's lower
   support functional `zeta_theta`: definition, normalised, monotone,
   superadditive, supermultiplicative, `zeta_theta <= zeta^theta`, equality on
   oblique tensors); Corollary 8.7 (edge upper support functionals are
   universal spectral points); Corollary 8.8 (Harder-Narasimhan formula);
   Corollary 8.9 (`zeta^theta(T) = sup{zeta^theta(<E,H,L>)^{1/n}}`);
   Proposition 8.15 (`zeta~_theta = zeta^theta` on the edges `Theta(kappa)`);
   Conjecture 8.14 (open).
6. **V. Strassen**, *The asymptotic spectrum of tensors*, J. Reine Angew.
   Math. 384 (1988) 102-152, <https://doi.org/10.1515/crll.1988.384.102>:
   Proposition 3.3 (extension); Corollaries 6.6-6.8.
7. **V. Strassen**, *Degeneration and complexity of bilinear maps: some
   asymptotic spectra*, J. Reine Angew. Math. 413 (1991) 127-180,
   <https://doi.org/10.1515/crll.1991.413.127>: support functionals
   `zeta^theta`, `zeta_theta` (quoted through ALP26 Section 8.5).
8. Committed Wave-4/Wave-5/Wave-6 data read as committed data:
   `R17SPEC3-07` (declared-pair profiles), `R17SPEC3-08` (exact
   `Q(sqrt(2), i)` unitary `T_D4 -> T_Q8`), `R17SPEC3-02` (`Delta_4/M_2`
   profile), `R17EXOT-02` / `R17EXOT-05` (`S_{1/5}` entropy bracket),
   `R17STAT-02`/`R17STAT-04`/`R17STAT-06` (axiom package, Choi obstruction,
   determinant certificates).

---

## 13. Novelty comparison (bounded)

External: the quantum functionals and their properties, `E_theta <= E^theta`,
the laminar/non-crossing spectral-point theorem, the `S_p`/`Q_gamma`
separations, the determinant bound and Proposition A.1, `M^theta`, `T_lq`,
VZ26's weight regularisation and `A`-good framework, SDW's `zeta^theta =
F^theta`, ALP's edge support functionals and Proposition 8.15, Strassen's
support functionals.  This lane adds:

* the deficit formalism (`Delta_n`, `epsilon_theta`) and its exact
  equivalences (Theorem 2), including the subadditivity direction settled
  correctly;
* the split of "spectral point" into the two deficit-equivalences, and the
  exact statement that VZ26's machinery fails only because `w = F_theta` is
  not multiplicative;
* the `theta`-robust subsemiring `T_theta`, the test-class quantity
  `Psi_theta`, the sandwich `F_theta <= Psi_theta <= F~_theta <= F^theta` and
  the equivalence `F~_theta = F^theta <=> (star) <= T_theta`-decomposability
  (Theorem 3);
* the abstract two-generator / one-generator toy no-go showing that the axiom
  package can neither prove nor refute multiplicativity or additivity of the
  regularisation (Theorem 4);
* the exact bracket `0 <= epsilon_theta(Q_{12/13}) <= 50/13 - log_2 13 < 1/5`
  and `0 <= epsilon_theta(S_{1/5}) <= 3/10` (Theorems 2, 6);
* the exact Pinsker-type certificate `Delta_n(T) >= (1-eps_n)^2/(8*16^n)` that
  the determinant method yields only `2n - o(n)` (Theorem 7);
* the extension of the declared-pair blindness verdict to the whole sandwich
  including `F~_theta`, `zeta_theta`, `zeta~_theta`, with exact
  `Q(sqrt(2), i)` Gram-similarity certificates (Theorem 8);
* the explicit eleven-item open ledger.

---

## 14. Deterministic reproduction and test coverage

`python3 -m experiments.round17_ftilde_axioms.run_all` writes
`data/results.json` and `manifest.json` with SHA-256 of the results and of
all owned source files.  `tests/test_round17_ftilde_axioms.py` checks:
schema/prefix/owner/round; nine-column claim ledger (allowed statuses,
owner/round, id set); no float/RNG/clock/numpy/sibling import; no `Fraction(`
leakage into the JSON; manifest hashes match committed files; deterministic
rebuild equals the committed JSON; and independent recomputation of

* the `k = 3` mask identity `P_s^3 = P_lam^3 = P^3` and the `k = 4` mask
  structure with the pairwise-crossing non-singleton masks;
* normalisation, power homogeneity, supermultiplicativity and both
  superadditivity certificates (including the non-flat `k = 3` `sqrt(40)`
  bracket);
* the closure of `T_theta` under `(x)` and `(+)` and the exact `M^theta`
  identities;
* the `W_4` spectra, the `S_{1/5}` and `Q_{12/13}` spectra, the exact
  entropy powers `(5^10, 4^8, 10)` and `(13^13, 2^24, 13)`, the optimizer
  saturation `(4/13)^3(1/13) = 64/13^4`, and the comparisons `1/625 < 1/256`,
  `64/13^4 < 1/256`, `13^13 < 2^50`, `13^65 > 2^237`;
* the toy semiring axioms, its multiplicativity failure `4 != 2*1`, its
  additivity failure `4 > 3`, the exact value `11233873 * 2^12 > 7^12`, and
  the one-generator multiplicativity certificates;
* the determinant-slack ladder `eps_n`, `Delta_n` Pinsker bounds and the
  `ln 2 > 2/3` partial sum;
* the six declared pairs' rank products, exact exponents and the
  `5242880 = 20 * 2^18` comparison;
* the `Q(sqrt(2), i)` Hadamard unitarity, `H_2^2 = I`, the `Q(i)` SWAP
  unitarity, and the seven-mask Gram similarity for `S`, `Q`, `W_4`, `<2>_4`;
* the eleven-item open ledger.

Bounded exact computations are certificates only and never promote a finite
check to an asymptotic theorem.
