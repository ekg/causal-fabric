# Round-17 Wave-3 lane `round17_minfty_adv` — asymptotic-restriction monotonicity and determination power of `M^∞`

Owner: `round17-minfty-adv` · Round 17 · Wave 3 · claim prefix `R17MINF-` ·
owned paths `experiments/round17_minfty_adv/`,
`tests/test_round17_minfty_adv.py`.
Commands: `python3 -m experiments.round17_minfty_adv.run_all` (writes
`data/results.json` and `manifest.json`) and
`python3 -m pytest -q tests/test_round17_minfty_adv.py`.

All evidence in this lane is **exact**: integers, `fractions.Fraction`, exact
rational characteristic polynomials (Newton power sums over `Q`), symbolic
entropies in `Q[log_2 p]` by prime factorisation, and the real biquadratic field
`Q(√2,√3)` for one moment-polytope witness.  There is **no floating point, no
randomness, no wall clock and no sibling-lane import**.  Bounded exact
computations support proofs and never prove an asymptotic or all-`n` statement.
Status labels: **proved**, **independently reproduced**, **numerically
supported** (unused), **conjectural**, **refuted**.

`web_search` startup check (required by the Round-17 brief) was performed; the
search response id is **`my0aesp57xlyob`** (provider `openai`, query
`asymptotic restriction monotonicity tensor spectral points asymptotic spectrum
quantum functionals Christandl Vrana Zuiddam`).  Primary CVZ source
`arXiv:1709.07851v3` was fetched from ar5iv (response id
**`my0agmtrqqwuiq`**).  The moment-polytope preprint `arXiv:2503.22633v1` was
fetched (abstract **`my0agl0a5vxi7k`**, full HTML **`my0ahcs9oaylym`**).  All
are recorded in `data/results.json["conventions"]["web_search_startup"]`.

---

## 0. Short answer / verdicts

1. **Rank mass bound (`R17MINF-L1`, proved).**  If `T` has cut-`A` flattening
   rank `r_A`, then every `μ ∈ M^∞(T)` satisfies `μ_A([0,b]) ≤ r_A·b` for all
   `0 ≤ b ≤ 1/r_A`.  Exact rational certificate for `U_2` and `δ_{1/3}` at
   `b = 1/3`: `2·(1/3) = 2/3 < 1`.
2. **Tensor-power non-invariance (`R17MINF-01`, proved; refutes naive
   regularisation transfer).**  `M^∞(U_2^{⊗2}) = M^∞(U_4) ⊋ M^∞(U_2)`.
   Explicit rational witness: the all-cuts flat `δ_{1/3}` profile lies in
   `M(U_4)` as `ε→0` limit of the filter `diag(1,1,1,ε)` on party 0 (all six
   labelled-cut charpolys verified exactly for `ε ∈ {1/2,1/3,1/5}`) and is not
   in `M^∞(U_2)` (`μ([0,2/5]) ≤ (4/5)^t ≤ 4/5 < 1`; rooted flat `δ_{1/3}` at
   level `t` needs multiplicity `3^t > 2^t`).
3. **Unit-tensor asymptotic monotonicity (`R17MINF-02`, proved).**
   `U_d ≲ U_D ⇔ d ≤ D ⇔ M^∞(U_d) ⊆ M^∞(U_D)`; the separator for `D < r` is the
   all-cuts `δ_{1/r}` profile.  Single-atom profiles `δ_x`, `x ∈ [1/d,1]`, lie
   in `M^∞(U_d)`.
4. **Entropy-point transfer and monotonicity of regularised values
   (`R17MINF-03/04`, proved).**  If `S ≲ T`, then (a) `R_θ(S) ≤ R_θ(T)` for
   every bipartition distribution `θ`, and (b) for every finite rooted level
   `ν ∈ M^{(t)}(S)` the single-atom-per-cut entropy point
   `(δ_{2^{-H_A(ν)/t}})_A` lies in `M^∞(T)`.  Set inclusion
   `M^∞(S) ⊆ M^∞(T)` is **not** proved this way.
5. **Asymptotic-restriction monotonicity for general `n ≥ 3` is open**
   (`R17MINF-06`, conjectural).  Conditional refutation route via external
   `arXiv:2503.22633v1` Theorem 1.9 / Example 4.4: `U_4 ≲ M_2` (Strassen 1988
   Eq. (4.6)) and `p_4 = (u_2|u_3|u_4) ∈ Δ(U_4) \ Δ(M_2)` (Theorem 1.4).  The
   candidate separating profile `ε_*` with single-party spectra `(u_2,u_3,u_4)`
   lies in `M(U_4) ⊆ M^∞(U_4)`; whether it lies in `M^∞(M_2)` is open and holds
   if `x_t = (u_{2^t}|u_{3^t}|u_{4^t}) ∈ Δ(M_2^{⊗t})` for some `t ≥ 1` (`t=1`
   excluded by Theorem 1.4).  An explicit `Q(√2,√3)` balanced witness `P'_4`
   for `p_4 ∈ Δ(U_4)` is verified exactly (`P_A = 6 I_2`, `P_B = 4 I_3`,
   `P_C = 3 I_4`).
6. **Determination scope beyond CVZ singleton quantum functionals
   (`R17MINF-07/08`, proved).**  `M^∞` determines exactly all regularised lower
   quantum values `R_θ(T) = sup_t (1/t) E_θ(T^{⊗t})` for every
   `θ ∈ P(B)`, including non-singleton `θ` for `n ≥ 4`.  For singleton `θ`
   (all `θ` when `n=3`) `R_θ = E_θ`, so the determined CVZ quantum functionals
   are exactly `F_θ = 2^{E_θ}`.  For **all-cuts-flat** tensors,
   `R_θ(T) = E_θ(T) = Σ_b θ(b) log_2 r_b` for all `θ`; hence `Δ_4/M_2`,
   `T1_m/T2_m`, and the `OA/AME(4,4)` phase pair are invisible to every
   regularised quantum functional (`Δ_4/M_2`: `log_2 4` for all `θ`;
   `OA`: uniform `θ` value `20/7` bits; `T1_m/T2_m`: matched minimal-mask ranks
   `{8,4,4,4,8,8,2}`).
7. **Full `n ≥ 3` universal spectral-point determination remains conditional**
   (`R17MINF-09`, conjectural): `M^∞` equality forces all universal spectral
   points equal if the CVZ quantum simplex exhausts the asymptotic spectrum;
   for `Δ_4/M_2`, `M^∞` equality is open and would give a separation if
   `ω > 2`.
8. **`D4/Q8`**: `M^∞` and all spectral points coincide because the four-party
   group tensors are locally unitary equivalent (explicit `Q(√2,i)` unitary in
   `R17REG-07`, cited not imported).

Honest negatives: no unconditional counterexample to asymptotic monotonicity of
`M^∞` is constructed; no separation is claimed for `Δ_4/M_2`, `T1_m/T2_m`, or
the `OA/AME` phase pair at the level of `M^∞`; `M^∞` is not tensor-power
invariant, but that alone does not imply failure of asymptotic monotonicity.

---

## 1. Definitions, fields, hypotheses, caps

Machine-readable in `data/results.json["conventions"]`.

| item | declaration |
|---|---|
| party set | `[n] = {0,…,n−1}`; labelled cut `A` nonempty proper subset; complement spectra agree for pure tensors |
| reduced state | `ρ_A(T) = Tr_{A^c}|T><T| / <T,T>` |
| profile measure | `μ_A(T) = Σ_{λ_i>0} λ_i δ_{λ_i}`; total mass `1`; weights equal eigenvalues; zero multiplicity recorded by format dimension |
| `M(T)` | closure of `{B((A_1⊗…⊗A_n)T) : A_i ∈ GL(V_i)}` in the compact product of probability-measure spaces |
| `M^{(t)}(T)` | `M(T^{⊗t})` |
| root map | `r_t` pushes atom `λ` to `λ^{1/t}` preserving weights |
| `M^∞(T)` | weak closure of `∪_{t≥1} r_t(M^{(t)}(T))` |
| restriction | `S ≤ T` iff `S = (A_1⊗…⊗A_n)T` with local linear maps |
| asymptotic restriction | `S ≲ T` iff for every `ε>0` there are arbitrarily large `n` with `S^{⊗n} ≤ T^{⊗m_n}`, `m_n/n → 1` |
| entropy | `H(μ) = −Σ w_i log_2(atom_i)`; exact symbolic representation in `Q[log_2 p]` |
| `R_θ(T)` | `sup_{μ∈M^∞(T)} H_θ(μ) = sup_t (1/t) E_θ(T^{⊗t})` (proved in regular lane and re-used) |
| fields | central certificates rational in `Q` or `Q(√2,√3)`; general theorems over `C` |
| caps | `matrix_size_max=16`, `root_scale_t_max=4`, `filtered_diag_eps_count=3`, `four_party_local_dim_max=8`, `oa_order=4`, `unit_tensor_d_max=4`, `bipartite_matrix_size_max=4` |

Bounded exact scans are certificates only.

---

## 2. Rank mass bound and single-copy/degeneration monotonicity

### 2.1 `R17MINF-L1` — rank mass bound (proved)

**Lemma.** Let `T` be a nonzero `n`-party tensor with cut-`A` flattening rank
`r_A`.  Then every `μ ∈ M^∞(T)` satisfies `μ_A([0,b]) ≤ r_A·b` for all
`0 ≤ b ≤ 1/r_A`.

**Proof.**  Let `μ_t = r_t(ν)` with `ν ∈ M^{(t)}(T) = M(T^{⊗t})` and
`ν = Σ_{i=1}^m λ_i δ_{λ_i}` on cut `A`.  Flattening rank is multiplicative
under tensor powers (`r_A(T^{⊗t}) = r_A^t`) and invariant under invertible local
filters, so `m ≤ r_A^t`.  Then
```
μ_t([0,b]) = Σ_{λ_i^{1/t} ≤ b} λ_i ≤ m·b^t ≤ (r_A b)^t ≤ r_A b
```
because `r_A b ≤ 1`.  For a weak limit `μ = lim_j μ_{t_j}` use a continuous test
function `f` with `f=1` on `[0,b]` and `f=0` outside `[0,b+ε]`, choosing `ε>0`
so that `r_A(b+ε) ≤ 1`; then `∫ f dμ ≤ r_A(b+ε)`, and letting `ε → 0` gives
`μ([0,b]) ≤ r_A b`.

**Exact certificate** (`results.json["rank_mass_bound"]`): for `U_2` (`r_A=2`),
`b=1/3`, `r_A b = 2/3 < 1`, so the all-cuts flat `δ_{1/3}` profile (mass `1` on
`[0,1/3]`) is not in `M^∞(U_2)`.  At `b=2/5`, `r_A b = 4/5 < 1`, the same
exclusion with slack.  More generally `U_d` against `δ_{1/r}` for `(d,r) ∈
{(2,3),(2,4),(3,4),(2,5)}`: `b=(1/r+1/d)/2` gives `d·b < 1` exactly.

### 2.2 `R17MINF-05` — single-copy restriction and degeneration (independently reproduced)

If `S = (⊗A_i)T`, then `S^{⊗t} = (⊗A_i^{⊗t})T^{⊗t}` and
`M(S^{⊗t}) ⊆ M(T^{⊗t})` for every `t`; applying `r_t` and taking closures
gives `M^∞(S) ⊆ M^∞(T)`.  If `S ∈ cl(GL·T)`, approximate by invertible filters
`g^{(k)}·T → S`; then `(g_i^{(k)})^{⊗t}` is invertible still, so
`S^{⊗t} ∈ cl(GL·T^{⊗t})` and `M(S^{⊗t}) ⊆ M(T^{⊗t})`.  Compactness, GL
invariance and `M(T) ⊆ M^∞(T)` are as in `R17REG-01`; exact conventions are
re-verified on the lane's `U_2`, `U_4`, `Δ_4`, `M_2` profiles.

---

## 3. Unit tensors: complete asymptotic monotonicity (`R17MINF-02`)

Let `U_d = Σ_{i=1}^d e_i^{⊗n}` in `(C^d)^{⊗n}` (n ≥ 2).  Exact profiles:
`U_2` all cuts flat rank 2 (`charpoly x² − x + 1/4`), `U_4` all cuts flat rank 4
(`charpoly x⁴ − x³ + x²/4 − x/16 + 1/256`).

**Theorem.**
1. `U_d ≲ U_D ⇔ d ≤ D`.  (Flattening rank is monotone under restriction and
   multiplicative under `⊗`, so `d^n ≤ D^{m_n}` with `m_n/n → 1` forces `d ≤ D`;
   conversely `d ≤ D` gives `U_d ≤ U_D` by restricting to the first `d` basis
   vectors.)
2. `M^∞(U_d) ⊆ M^∞(U_D) ⇔ d ≤ D`.  For `D < r`, the all-cuts flat
   `δ_{1/r}` profile is `B(U_r)` itself at level `t=1` (all cuts flat rank
   `r`), hence lies in `M(U_r)`.  By
   the rank mass bound at `b ∈ (1/r, 1/D)` (e.g. midpoint), any element of
   `M^∞(U_D)` has mass at most `D·b < 1` on `[0,b]`, while `δ_{1/r}` has mass
   `1` there (`1/r < b`).  Hence the profile is not in `M^∞(U_D)`.
3. `δ_x ∈ M^∞(U_d)` for every `x ∈ [1/d,1]`: at level `t` choose flat rank
   `m_t = floor(x^{-t}) ≤ d^t` (possible for `x > 1/d`; boundary `x=1/d` by
   limit), whose rooted profile is `δ_{m_t^{-1/t}} → δ_x`.

Thus on the unit-tensor class asymptotic restriction monotonicity holds and is
even characterized by the `M^∞` inclusion.  This does **not** extend to general
balanced tensors with the same flattening ranks (e.g. `M_2`, whose `M(M_2)` is
strictly smaller than `M(U_4)` conditionally on `arXiv:2503.22633v1` Theorem
1.4).

---

## 4. Tensor-power non-invariance (`R17MINF-01`, proved; refutes naive transfer)

**Theorem.**  `M^∞(U_4) ⊋ M^∞(U_2)`, where `U_4 = U_2^{⊗2}` under the
lexicographic identification `(C²)^{⊗2} ≅ C⁴`.  Consequently `M^∞` is not
invariant under tensor powers and is not determined by the tensor-power
equivalence class.

**Proof of the strict inclusion.**  `U_2 ≤ U_4` (restriction to the first two
basis vectors), so `M^∞(U_2) ⊆ M^∞(U_4)`.  Consider the all-cuts flat
`δ_{1/3}` profile (`ε_*` for rank 3).

*Membership in `M(U_4)`.*  Apply `G_0 = diag(1,1,1,ε)` on party 0 and identity
on the other parties to `U_4 = Σ_{i=0}^3 e_i⊗e_i⊗e_i`.  The transformed tensor
is `Σ_i a_i⊗e_i⊗e_i` with `a_0=e_0,a_1=e_1,a_2=e_2,a_3=ε e_3`.  Every
labelled cut has reduced spectrum
```
(1/(3+ε²), 1/(3+ε²), 1/(3+ε²), ε²/(3+ε²))
```
(exact: cut `{0}` gives `diag(1,1,1,ε²)/(3+ε²)`; cut `{1}` or `{2}` gives the
same; a 2-party cut is the complement of a single-party cut for a pure state
and has the same nonzero spectrum).  Exact rational characteristic polynomials
are verified for `ε ∈ {1/2, 1/3, 1/5}` on all six labelled cuts
(`results.json["tensor_power_noninvariance"]["filtered_U4_family"]`).  The
limit `ε → 0` is the flat rank-3 profile `δ_{1/3}` on every cut, so
`ε_* ∈ M(U_4) ⊆ M^∞(U_4)`.

*Non-membership in `M^∞(U_2)`.*  At level `t`, `U_2^{⊗t} = U_{2^t}` has cut
flattening rank `2^t`; any rooted profile has atoms `λ_i^{1/t}` with weights
`λ_i`, `m ≤ 2^t`.  For `b = 2/5`, mass on `[0,b]` is at most
`m·b^t ≤ (2·(2/5))^t = (4/5)^t ≤ 4/5 < 1` for every `t ≥ 1`, and weak limits
retain the bound by a continuous test function equal to `1` on `[0,2/5]` and
supported in `[0,b']` with `b'<1/2`.  Since `δ_{1/3}` has mass `1` on `[0,2/5]`, it
is not in `M^∞(U_2)`.  As an independent finite-level check, a rooted
`δ_{1/3}` at level `t` requires preimage multiplicity `3^t`, exceeding the
rank `2^t` (exact integer inequality `3^t > 2^t` verified for small `t` and
true for all `t ≥ 1`). ∎

**Consequence.**  Any monotonicity proof that replaces `S` by `S^{⊗n}` and
then silently uses `M^∞(S^{⊗n}) = M^∞(S)` is invalid.  The asymptotic
restriction inclusion argument must therefore control how the root
regularisation interacts with tensor powers; §5 proves only the entropy-point
transfer that does go through.

---

## 5. Entropy-point transfer and monotonicity of regularised values

### 5.1 `R17MINF-03` — entropy-point transfer (proved)

For a profile `μ` and cut `A`, let `Φ_A(μ) = δ_{2^{-H_A(μ)}}` and
`Φ(μ) = (Φ_A(μ))_A`.

**Lemma.**  If `S ≲ T`, then for every `t ≥ 1` and every `ν ∈ M^{(t)}(S)`, the
full profile `Φ(ν/t)` with cut-`A` single atom `2^{-H_A(ν)/t}` lies in
`M^∞(T)`.

**Proof.**  Write `ν = B(X)` with `X = (⊗A_i) S^{⊗t}` (approximation handles
the closure).  For each `n`, `X^{⊗n} = (⊗A_i^{⊗n}) S^{⊗tn}` and the profile of
`X^{⊗n}` is the `n`-fold multiplicative convolution `ν^{*n}` (eigenvalues and
weights multiply; exact identity verified in §8).  Asymptotic restriction gives
`S^{⊗n} ≤ T^{⊗m_n}` with `m_n/n → 1`; raising to the `t`-th tensor power yields
`S^{⊗tn} ≤ T^{⊗t m_n}`, hence `ν^{*n} ∈ M^{(t m_n)}(T)` and
`r_{t m_n}(ν^{*n}) ∈ M^∞(T)`.  On cut `A`, if `ν = Σ_i ν_i δ_{λ_i}`, the
atoms of `r_{t m_n}(ν^{*n})` are `(λ_{i_1}···λ_{i_n})^{1/(t m_n)}`; by the law
of large numbers for the product distribution they converge to
`exp((1/t) Σ_i ν_i log λ_i) = 2^{-H_A(ν)/t}`.  Since `M^∞(T)` is weak-closed,
the limit profile belongs to `M^∞(T)`. ∎

A cleaner consequence is the monotonicity of the **scalar** regularised values:

### 5.2 `R17MINF-04` — regularised quantum functionals are asymptotically monotone (proved)

For every `θ ∈ P(B)`, `S ≲ T` implies `R_θ(S) ≤ R_θ(T)` where
`R_θ(T) = sup_{μ∈M^∞(T)} H_θ(μ) = sup_t (1/t) E_θ(T^{⊗t})`.  Proof:
`S^{⊗n} ≤ T^{⊗m_n}` gives `E_θ(S^{⊗n}) ≤ E_θ(T^{⊗m_n})`; divide by `n`, use
`m_n/n → 1` and Fekete's lemma
(`(1/n)E_θ(S^{⊗n}) → R_θ(S)`, `(1/m_n)E_θ(T^{⊗m_n}) → R_θ(T)`).

**What this does not prove.**  `R_θ` is only a family of support functions of
entropy vectors; set inclusion `M^∞(S) ⊆ M^∞(T)` requires controlling
multi-atom profiles.  The transfer lemma collapses a rooted level to a
single-atom entropy point per cut, so it does not close the inclusion.

---

## 6. Asymptotic-restriction monotonicity: exact status and conditional reduction

### 6.1 What is open

For general `n ≥ 3`, the implication
```
S ≲ T   ⟹   M^∞(S) ⊆ M^∞(T)
```
is **open** in this lane.  It is proved for `n=2` (bipartite rank
classification, `R17REG-03`) and for unit tensors (§3).

### 6.2 Conditional refutation route (`R17MINF-06`)

External primary results (fetched; cited, not reproved):

- `arXiv:2503.22633v1` **Theorem 1.4** (`n=2, c=4`):
  `p_4 = (u_2 | u_3 | u_4) = (1/2,1/2,0,0 | 1/3,1/3,1/3,0 | 1/4,1/4,1/4,1/4)
  ∈ Δ(U_4) \ Δ(M_2)`.
- `arXiv:2503.22633v1` **Theorem 1.9 / Example 4.4**: `U_4 ≲ M_2`
  (Strassen 1988 Eq. (4.6)), while `Δ(U_4) ⊄ Δ(M_2)`.

Explicit lane certificate for the `Δ(U_4)` side (`build_p4_and_witness`):

- Rational restriction `P_4 = (A⊗B⊗C)U_4` with `A ∈ Q^{2×4}`, `B ∈ Q^{3×4}`,
  `C ∈ Q^{4×4}` (Lagrange interpolation, support 6).  Its slices are
  `S_0=[I_3|0]`, `S_1=[0|I_3]`; every nonzero rational combination has rank 3,
  so `minrank(P_4)=3` (exact sampled checks in results; symbolic determinants
  `β_0^3`, `β_1^3`).
- Over `Q(√2,√3)`, `D_B = diag(√3,√6,√3)`, `D_C = diag(1,√3/3,√3/3,1)` give
  `P'_4 = (I⊗D_B⊗D_C)P_4` with exact partial traces
  `P_A(P'_4) = 6 I_2`, `P_B(P'_4) = 4 I_3`, `P_C(P'_4) = 3 I_4`, all trace
  `12`; normalized spectra are `u_2, u_3, u_4`, i.e. `p_4 ∈ Δ(U_4)`.
- `P'_4` (padded to `C⁴⊗C⁴⊗C⁴` by zero rows) is a limit of invertible local
  maps applied to `U_4`, so the profile `ε_*` with single-party spectra
  `(u_2, u_3, u_4)` (`δ_{1/2}`, `δ_{1/3}`, `δ_{1/4}` and complementary cuts)
  lies in `M(U_4) ⊆ M^∞(U_4)`.

**Reduction.**  If `ε_* ∉ M^∞(M_2)` then `U_4 ≲ M_2` but
`M^∞(U_4) ⊄ M^∞(M_2)`, refuting asymptotic monotonicity of `M^∞` (conditionally
on Strassen Eq. (4.6) / Theorem 1.9 Example 4.4).

**Why `ε_* ∈ M^∞(M_2)` is open.**  At level `t`, a rooted profile realizing
cut-`A` `δ_{1/2}`, cut-`B` `δ_{1/3}`, cut-`C` `δ_{1/4}` requires the preimage
eigenvalue vectors
```
x_t = ( (1/2)^t × 2^t, 0… | (1/3)^t × 3^t, 0… | (1/4)^t × 4^t )
    = (u_{2^t} | u_{3^t} | u_{4^t})
```
padded to length `4^t`.  If `x_t ∈ Δ(M_2^{⊗t})` for some `t ≥ 1`, then
`ε_* ∈ r_t(M^{(t)}(M_2)) ⊆ M^∞(M_2)` exactly.  For `t=1`, `x_1 = p_4` and
`p_4 ∉ Δ(M_2)` by Theorem 1.4.  For `t ≥ 2` the membership is a genuine
moment-polytope question about the tensor powers `M_2^{⊗t}` (local group
`GL_{4^t}`); it is not implied by the `t=1` theorem and is left **open**.
This is an honest scoped obstruction: no unconditional refutation is claimed.

---

## 7. Determination power of `M^∞` for `n ≥ 3`, and explicit pairs

### 7.1 `R17MINF-07` — exact determination scope (proved)

From `R17REG-02` (reviewed) and §5, for every nonzero tensor `T` and every
`θ ∈ P(B)`:
```
sup_{μ∈M^∞(T)} H_θ(μ) = sup_{t≥1} (1/t) E_θ(T^{⊗t}) =: R_θ(T).
```
Hence `M^∞(T)` determines `R_θ(T)` for every `θ`, including non-singleton `θ`
when `n ≥ 4`.  If `θ` is a singleton bipartition distribution, `E_θ` is a
universal spectral point (CVZ Corollary 3.31) and is multiplicative, so
`E_θ(T^{⊗t}) = t E_θ(T)` and `R_θ(T) = E_θ(T)`.  For `n = 3` every
bipartition is `{j}|j^c`, so `P_s(B) = P(B)` and `M^∞` determines exactly the
CVZ quantum functionals `F_θ = 2^{E_θ}`.  For `n ≥ 4` and non-singleton `θ`,
`R_θ` is a regularised quantity which can in principle exceed `E_θ`; this is
the extension beyond single-copy CVZ quantum functionals.  (No strict example
`R_θ > E_θ` is exhibited in this lane.)

### 7.2 `R17MINF-08` — all-cuts-flat tensors (proved)

If every labelled cut `b` of `T` is flat with flattening rank `r_b`, then at the
identity profile `H(ρ_b) = log_2 r_b`; for any local invertible filter the
flattening rank `r_b` is preserved, so `H(ρ_b(filtered T)) ≤ log_2 r_b` by the
rank entropy bound.  Hence for every `θ`, `E_θ(T) = Σ_b θ(b) log_2 r_b`.
Since `T^{⊗t}` is again all-cuts-flat with ranks `r_b^t`,
`E_θ(T^{⊗t}) = t Σ_b θ(b) log_2 r_b` and `R_θ(T)=E_θ(T)` for every `θ`.
Consequently any two all-cuts-flat tensors with the same cut-rank profile have
identical `R_θ` for every `θ`.

### 7.3 Exact comparisons of the requested pairs

All profile entries below are computed exactly from rational Gram matrices
(`results.json["determination_scope"]`).

| pair | complete profile | regularised quantum values | `M^∞` status |
|---|---|---|---|
| `D4` vs `Q8` | isospectral (cited); explicit LU map `Q(√2,i)` in `R17REG-07` | all equal (LU) | **equal** (LU ⊆ GL) |
| `OA/AME(4,4)` `T_+` vs `T_-` | both all cuts maximally mixed: minimal masks ranks `{4,4,4,4,16,16,16}` (1\|3 rank 4, 2\|2 rank 16) | all `R_θ` equal; uniform `θ` = `20/7` bits; non-LU invariant 256≠208 (cited) | **open** |
| `T1_m` vs `T2_m` (`m=1`, four-party connected) | both all cuts flat: minimal-mask ranks `{8,4,4,4,8,8,2}` (`A,B,AB,C,AC,BC,ABC` ranks `[8,4,8,4,8,4,2]`) | all `R_θ` equal; uniform `θ` exact | **open** |
| `Δ_4` vs `M_2` | both balanced, all cuts flat rank 4, identical complete charpolys | all `R_θ = log_2 4` for every `θ` | **open** (conditional `M` differs, Theorem 1.4) |

For `T1_m/T2_m`, the exact ranks confirm connectivity (all ranks `>1`) and the
known rank separation (`R(T2)=8`, `R(T1) ≥ 9`); the flatness makes all
regularised quantum functionals blind.  For `OA/AME(4,4)`, all 14 labelled
cuts are maximally mixed with rank `4` on `1|3` and `16` on `2|2`, consistent
with `R17REG-08`/`R17ISO`.

### 7.4 `R17MINF-09` — conditional full determination

If every universal spectral point is determined by the singleton CVZ quantum
functionals (e.g. the quantum simplex exhausts the asymptotic spectrum), then
`M^∞(T)=M^∞(S)` forces all universal spectral points equal.  Conversely, any
`M^∞`-equal pair separated by a universal spectral point gives a point outside
the quantum simplex.  For `Δ_4/M_2`, all `R_θ` agree (all-cuts-flat), so a
separator cannot be a quantum functional; it would need `ω > 2` (as in
`R17BAL`), while `M^∞(Δ_4)=M^∞(M_2)` remains open.

---

## 8. Direct sum / tensor product / degeneration behaviour (`R17MINF-12`)

**Tensor product (proved).**  `ρ_A(T⊗S) = ρ_A(T)⊗ρ_A(S)`, so
`μ_A(T⊗S) = μ_A(T) * μ_A(S)` (multiplicative convolution: atoms multiply,
weights multiply).  Exact check: filtered `U_2` with `diag(1,2)` on party 0 has
measure `[(1/5,1/5),(4/5,4/5)]`, `U_2` has `[(1/2,1)]`, convolution
`[(1/10,1/5),(2/5,4/5)]`; the computed characteristic polynomial of the
product tensor's cut-0 reduced state matches exactly.

**Direct sum (proved).**  `P_A(T⊕S) = P_A(T) ⊕ P_A(S)`, hence with
`α = ||T||²/(||T||²+||S||²)`,
`μ_A(T⊕S) = α·s_α^* μ_A(T) + (1−α)·s_{1−α}^* μ_A(S)` where `s_α` maps atom
`a` to `α a` keeping weights and the outer `α` scales weights (total mass
`α + (1−α) = 1`).  Exact checks:
- unequal norms (`U_2` and `2U_2`, `α=1/5`): measure
  `[(1/10,1/5),(2/5,4/5)]`, characteristic polynomial matches exactly;
- `U_2 ⊕ U_2` has the all-cuts flat rank-4 profile of `U_4` exactly.

These formulas describe profile operations; they do not yield a closed
description of `M^∞(T⊕S)` or `M^∞(T⊗S)`.

---

## 9. Naive-transfer counterexamples (`R17MINF-12`) and obstruction register

- *Refuted:* `M^∞(T^{⊗k}) = M^∞(T)` for all `k` (`U_2` vs `U_4`).  This is a
  **regularisation transfer failure**: `M^∞` is sensitive to the chosen tensor
  representative, not just its tensor-power class.
- *Refuted:* `M^∞` equality is equivalent to equality of complete profiles:
  bipartite `diag(1,1)` and `diag(1,2)` have charpolys `x²−x+1/4` vs
  `x²−x+4/25`, both rank 2, hence the same `M` and `M^∞`.
- *Refuted (reproduced from `R17REG-06`):* regularisation does not enlarge `M`:
  rooted `t=2` profile `(1/9)δ_{1/3}+(8/9)δ_{2/3}` is in `M^∞(U_2) \ M(U_2)`.
- *Open / conditional:* equal complete profile `B` implies equal `M^∞`; for
  `Δ_4/M_2` the profiles are equal while `M` differs conditionally and `M^∞`
  equality is open.
- *No-go:* all-cuts-flat matched-rank pairs are invisible to all `R_θ`
  (regularised quantum functionals).

Obstruction register `O1–O8` in `results.json["obstruction_register"]`:
`O1` rank mass bound; `O2` tensor-power non-invariance; `O3` monotone `R_θ`;
`O4` open set inclusion under `≲`; `O5` conditional `U_4/M_2` reduction;
`O6` conditional `n≥3` full determination; `O7` flat-pair quantum blindness;
`O8` bounded caps are certificates only.

---

## 10. Open questions and residual risks

1. **Asymptotic-restriction monotonicity of `M^∞` for `n ≥ 3`.**  Open; proved
   for `n=2` and unit tensors; conditional refutation route via `U_4 ≲ M_2`
   reduced to the open all-`t` moment-polytope membership
   `(u_{2^t}|u_{3^t}|u_{4^t}) ∈ Δ(M_2^{⊗t})`.
2. **`ε_* ∈ M^∞(M_2)`.**  Open; `t=1` excluded by external Theorem 1.4, `t ≥ 2`
   unknown.
3. **`M^∞(Δ_4)` vs `M^∞(M_2)`.**  Open; if equal and `ω > 2`, `M^∞` equality
   fails to determine universal spectral points.
4. **`M^∞` equality for `T1_m/T2_m` and OA/AME phase pair.**  Open; only their
   regularised quantum values are proved equal.
5. **Strictness `R_θ > E_θ`.**  Not exhibited for non-singleton `θ`, `n ≥ 4`.
6. **Conditional sources.**  The only external theorem used is
   `arXiv:2503.22633v1` (Theorems 1.4, 1.9, Example 4.4, Lemma 3.1) with
   Strassen 1988 Eq. (4.6); it is cited and never promoted to an unconditional
   lane theorem.  `ω` is symbolic; no unverified lower bound is used.
7. **Definition sensitivity.**  Only the root pushforward regularisation `r_t`
   of `R17REG` is analysed; other regularisations (Rényi/log moments) may
   behave differently.
8. **Bounded caps.**  All exact checks (`matrix_size_max=16`, `t≤4`, etc.) are
   certificates only.

---

## 11. Sources (exact versions, URLs, theorem numbers)

1. **Matthias Christandl, Péter Vrana, Jeroen Zuiddam**, *Universal points in
   the asymptotic spectrum of tensors*, arXiv:1709.07851v3 (J. Amer. Math. Soc.
   36(1) 2023, 31–79).  URL <https://arxiv.org/abs/1709.07851>; fetched
   <https://ar5iv.labs.arxiv.org/html/1709.07851> (response id
   `my0agmtrqqwuiq`).  Used: Definition 3.15 (`H_θ`), Definition 3.16
   (`E_θ`), Theorem 3.19 (rank entropy upper bound and monotonicity),
   Theorem 3.24, Theorem 3.30 (`E^θ=E_θ` singleton), Corollary 3.31
   (`F^θ=F_θ` universal spectral points), Definition 3.32 (quantum simplex).
2. **Maxim van den Berg, Vladimir Lysikov, Harold Nieuwboer, Michael Walter,
   Jeroen Zuiddam**, *The moment polytope of matrix multiplication is not
   maximal*, arXiv:2503.22633v1 (2025-03-28).  URL
   <https://arxiv.org/abs/2503.22633>; fetched
   <https://arxiv.org/html/2503.22633v1> (response id `my0ahcs9oaylym`;
   abstract response `my0agl0a5vxi7k`).  Used: Definition 1.1 (moment
   polytope), Theorem 1.2, Theorem 1.4 (`p_4 ∈ Δ(U_4)\Δ(M_2)`), Theorem 1.9,
   Example 4.4 (`U_{m²} ≲ M_m`, Strassen 1988 Eq. (4.6)), Lemma 3.1
   (uniform points and semistability).  Preprint; treated as cited external
   theorem with independently verified exact finite ingredients (`P_4`,
   `minrank(P_4)=3`, `P'_4` balanced over `Q(√2,√3)`).  The inequality
   `p_4 ∉ Δ(M_2)` and `U_4 ≲ M_2` are **not** reproved here.
3. **Volker Strassen**, *The asymptotic spectrum of tensors*, J. reine angew.
   Math. 384 (1988) 102–152, Eq. (4.6) (`U_{m²} ≲ M_m`), cited via
   `arXiv:2503.22633v1` Example 4.4.
4. **Sibling Round-17 lanes (cited, not imported):**
   - `experiments/round17_regular/notes.md` — definitions of `M`, `M^∞`,
   entropy scaling, bipartite classification, D4/Q8 LU collapse, OA/AME
   obstruction, Rule-150;
   - `experiments/round17_balanced/notes.md` — `P_4 ≤ Δ_4`, moment polytope
   separation `p_4`, `ω>2` conditional structure;
   - `experiments/round17_fourparty/notes.md` — `T1_m/T2_m` connected balanced
   matched-`B` family, exact cut ranks;
   - `experiments/round17_isospectral/notes.md` — `OA/AME(4,4)` phase pair and
   degree-4 LU invariant `256` vs `208`.
5. **Round-17 brief and lane board:** `ROUND17_BRIEF.md`,
   `LANE_BOARD_ROUND17.md`; prefix `R17MINF-` registered in
   `tools/build_claims.py`.

---

## 12. Reproduction

```
python3 -m experiments.round17_minfty_adv.run_all     # writes data/results.json + manifest.json
python3 -m pytest -q tests/test_round17_minfty_adv.py
python3 tools/verify_manifests.py
```

`manifest.json` records `lane`, `owner`, `round`, `prefix`, `command`,
`test_command`, `results_file`, `results_sha256`, `results_bytes`,
`check_count`, `check_failures`, `claim_count`, `parameters` (caps and web
search/fetch response ids) and `source_sha256` of all owned files.  Deterministic
reruns produce byte-identical `data/results.json` and `manifest.json`.
