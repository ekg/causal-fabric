# Round-17 Wave-3 lane `spectral_adv2` — flat matched-B pairs, non-laminar upper quantum functionals, grouped/support points, and sharp no-go theorems

Owner: `round17-spectral-adv2` · round 17 · claim prefix `R17SPEC2-` ·
lane directory `experiments/round17_spectral_adv2/` · test file
`tests/test_round17_spectral_adv2.py`.

Commands:

```bash
python3 -m experiments.round17_spectral_adv2.run_all
python3 -m pytest -q tests/test_round17_spectral_adv2.py
python3 tools/verify_manifests.py
```

All central arithmetic is exact (`int`, `fractions.Fraction`, and the exact
quadratic field `Q(sqrt(2), i)` for the D4/Q8 Fourier unitary). No floating
point, randomness, wall clock, or sibling-lane import enters `core.py`,
`sections.py`, `run_all.py`, `data/results.json` or `manifest.json`. Bounded
finite computations certify finite identities/orderings only and never prove an
unbounded or asymptotic statement.

**Startup web-search verification.** A `web_search` call was executed before
any file edit in this worktree. Recorded response id: **`my0aep422zz3sa`**
(provider `openai`, query "CVZ 1709.07851 quantum functionals upper quantum
functional spectral point bipartition"). Primary sources were then fetched and
read: CVZ (ar5iv HTML), ALP (arXiv HTML v2), Vrana–Zuiddam (arXiv HTML v1),
Botero et al. (arXiv HTML v2). Exact versions, URLs and theorem numbers are in
Section 10.

Status labels: **proved** (symbolic proof here plus exact certificates),
**independently reproduced** (named external theorem with exact version/theorem
number and exact finite certificate), **conditional** (explicit dependency),
**conjectural/open**, **refuted** (explicit counterexample). No broad novelty
claim over CVZ/VZ/BCFLN/ALP/SDW is made.

---

## 0. Short verdict

This lane asks for concrete non-quantum universal spectral points on 4-party
tensors and for sharp no-go theorems. It delivers **no unconditional universal
spectral point separating any declared matched-B pair** (consistent with
`round17_spectral` and `round17_fourparty`), and instead proves a precise
no-go package for a named subclass `QG4` together with exact evaluations and an
exact refutation of the natural non-laminar upper quantum functionals.

1. **Flat-cut quantum evaluation (Theorem 1).** For a complex tensor with every
   nontrivial cut marginal flat (normalized eigenvalue `1/r_b`), every
   noncrossing/laminar `theta` satisfies `E^theta(T)=E_theta(T)=sum_b theta_b
   log2 r_b` and `F^theta(T)=F_theta(T)=prod_b r_b^{theta_b}`. Exact
   certificates: `Delta_4/M_2`, `OA_plus/OA_minus`, `T1_m1/T2_m1`,
   `T1_m2/T2_m2`, all balanced with identical complete labelled profiles.
2. **Maximal-rank flat evaluation for every `theta` (Theorem 2).** If in
   addition `r_b=min(dim V_b,dim V_{b^c})` for every cut, the same formula holds
   for **all** `theta in P(B)`, including crossing/non-laminar distributions.
   Applications: `OA/AME(4,4)` phase pair (`20/7` exponent for uniform theta,
   value `2^(20/7)`) and `Delta_4/M_2` (`2`, value `4`). All upper/lower
   quantum functionals, crossing or laminar, are blind on these pairs.
3. **Non-laminar upper quantum functionals are not spectral points (Theorem 3,
   exact certificate).** On `U_2^4=<2>_4`, `n=4`, the ordered product
   `P^{AB}_{(2,1,1)}P^{BC}_{(2,2)}U_2^{tensor 4}` is nonzero (support
   `16 -> 36 -> 384`, norm² `1/4`), while the reverse order is zero. Hence for
   `theta=(1/2,1/2)`: `E^theta(U_2^4) >= (1/2)(3/2)+(1/2)(1)=5/4 > 1 =
   M^theta(U_2^4)` and `F^theta(U_2^4)>=2^(5/4)>2=F^theta(<2>_4)`. This is an
   exact reproduction of BCFLN26 Claim D.3 and Remark D.4: order dependence,
   failure of the rank bound `E^theta<=M^theta`, failure of normalization,
   hence non-spectrality. The parent-requested sharpening is therefore
   negative: the general bound `E^theta <= M^theta` is **false** for
   non-laminar `theta`; it holds precisely in the laminar regime (BCFLN26
   Proposition 3.2), and flat-cut all-`theta` constancy holds only under the
   maximal-rank condition.
4. **Support/edge functionals over `Q` (Theorem 4).** For flat tensors, the
   upper Strassen support functional and every ALP edge support functional on
   any three-mode grouping equal `prod_i r_i^{theta_i}` over `Q` (and any
   subfield of `C`). Proof: explicit row-space adapted rational bases give
   support-projection sizes `<= r_i`; CVZ Theorem 2.4(3) + Theorem 3.35 give
   the matching lower bound; field comparison `Q -> C` closes the gap.
   Consequently all grouped support/edge functionals are blind on the flat
   matched-B pairs.
5. **Grouping construction axioms (Theorem 5).** For any universal spectral
   point `F` on `ell`-tensors and any set partition `p` of `[k]`,
   `(grp_p F)(T)=F(M_p(T))` is a universal spectral point: monotonicity,
   multiplicativity, additivity and normalization are proved and certified. In
   particular grouped CVZ quantum functionals are blind on flat matched-B
   pairs.
6. **D4/Q8 no-go (Theorem 6).** Exact `Q(sqrt(2),i)` Fourier unitaries
   `U_D4,U_Q8`, `U=U_Q8^dagger U_D4` is unitary and `(U tensor^4)T_D4=T_Q8`
   on all 512 entries. Hence every universal spectral point (including every
   crossing `F^theta`) is equal on D4 and Q8. Note `AC|BD` has rank `20` and is
   not flat, so this pair is settled by LU equivalence rather than flatness.
7. **Laminar/T_lq extension no-go and `T1_m/T2_m` (Theorem 7).** For all
   `m>=1`, `T1_m,T2_m` have identical labelled cut ranks
   `r(S)=r0(S)*2^{#{r:A,D_r separated}}` with `r0=1` if `A,B,C` lie on one
   side and `4` otherwise; every cut is flat. Certified for `m=1,2`; symbolic
   all-`m` proof. Both lie in `T_lq`, so every Strassen/WZ universal extension
   of a laminar quantum functional from `T_lq` (BCFLN26 Proposition 4.3) is
   blind on the pair for every `m`.
8. **ALP higher-mode witness (Theorem 8).** Exact integer certificate of the
   strict gap in ALP26 Theorem 3.22: at `p=3^12=531441`, `q=2^12=4096`,
   `min(p,q)=4096 > 1586 = 2(sqrt(p)+sqrt(q))` and at `rho=1/3`,
   `2(p^{1/3}+q^{2/3})=2(81+256)=674 < 1586`. This certifies that a spectral
   point outside all grouped quantum functionals exists (external preprint
   theorem, nonconstructive). No explicit separator or matched-B value follows.
9. **Named subclass QG4 no-go (Theorem 9).** Every universal spectral point in
   the named subclass QG4 (quantum, laminar, support/edge, grouped, T_lq
   extensions) is blind on `Delta_4/M_2`, `OA/AME(4,4)`, `D4/Q8`, `T1_m/T2_m`.
   Scope is sharp: no claim is made outside QG4; existence of any separator
   remains open (`Delta_4/M_2` separator iff `omega>2`).

All open problems are preserved in Section 9 and claim `R17SPEC2-10`.

---

## 1. Definitions, conventions, fields, caps

- Parties `[k]={0,...,k-1}`; canonical bipartition masks carry bit 0;
  `1=A, 3=AB, 5=AC, 7=ABC(D), 9=AD(BC), 11=ABD(C), 13=ACD(B)` for `k=4`.
- `rho_b(T)=Tr_{b^c}|T><T|/<T,T>`; flattening rank `R_b(T)`.
- **Flat**: every nontrivial bipartition marginal has all nonzero eigenvalues
  equal to `1/r_b` where `r_b=R_b(T)`; equivalently the cut Gram matrix
  satisfies `G^2 = (tr G/rank) G` (checked exactly with integer arithmetic).
- **Maximal-rank flat**: additionally `r_b = min(dim V_b, dim V_{b^c})`.
- **Noncrossing/laminar** (CVZ Definition 3.14): bipartitions `{S,S^c}`,
  `{T,T^c}` are noncrossing iff one of `S subset T`, `T subset S`,
  `S cap T = empty` holds; a family is laminar if pairwise noncrossing. For
  `k<=3` all families are laminar; for `k=4` there are 7 bipartitions, 3
  crossing pairs `[[3,5],[3,9],[5,9]]`, 64 laminar and 64 non-laminar subsets
  of `2^7=128`.
- **CVZ upper quantum functional** (Definition 3.3): `E^theta(t)=sup` over
  tuples of Young diagrams `lambda^(b) |- n` with
  `prod_b P^{V_b}_{lambda^(b)} t^{tensor n} != 0` of
  `sum_b theta(b) H(lambda^(b)/n)`, where `H` is Shannon entropy in bits.
  Product order matters unless the projectors commute (CVZ Remark 3.4).
  `F^theta=2^{E^theta}`.
- **CVZ lower quantum functional** (Definition 3.16):
  `E_theta(t)=sup_{A_i in GL} sum_b theta(b) H(Tr_{b^c}((tensor A_i)t))`,
  `F_theta=2^{E_theta}`. Always `E_theta <= E^theta` (CVZ Theorem 3.24).
- **Strassen upper support functional** (CVZ Definition 2.3):
  `rho^theta(t) = min_{bases} H_theta(supp_C t)` where
  `H_theta(Phi)=max_{P in P(Phi)} sum_i theta(i) H(P_i)`; `zeta^theta=2^{rho^theta}`.
  It is additive and submultiplicative (CVZ Theorem 2.4).
- **ALP edge support functionals**: `theta in Theta_{(kappa)}` (edges of the
  three-dimensional simplex) for 3-mode tensors; universal over every field
  (ALP26 Theorem 1.1/Corollary 8.7), HN formula `sum_u n_u^rho m_u^{1-rho}`
  (Corollary 8.8).
- **`T_lq`** (BCFLN26 Definition 4.1): tensors on which all laminar upper and
  lower quantum functionals agree; unital sub-semiring (Proposition 4.2).
- Fields: exact certificates over `Q`; theorem applications over `C`;
  support-functional evaluation over `Q` and any subfield of `C`.
- Caps: 11 catalogue tensors; projector `n=4`, `D=4`; max grouped block side
  64; rational theta denominators `3,4,7`; bounded exact maps certify finite
  identities/orderings only.

---

## 2. Theorem 1 — flat-cut quantum evaluation (laminar)

**Theorem 1.** Let `T` be a nonzero complex `k`-party tensor with every
nontrivial bipartition marginal flat of rank `r_b`. Then for every noncrossing
`theta in P_nc(B)`:

```
E^theta(T) = E_theta(T) = sum_b theta(b) log2 r_b,
F^theta(T) = F_theta(T) = prod_b r_b^{theta_b}.
```

*Proof.*
Lower: for any local invertible filters `A_i in GL(V_i)`, the flattening rank
across `b` is invariant (`rank rho_b((tensor A_i)T) <= r_b`), so
`H(rho_b) <= log2 r_b`; at the identity, flatness gives `H(rho_b)=log2 r_b`.
Hence `E_theta(T)=sum_b theta(b) log2 r_b` (for every `theta`, laminar or not).
Upper: since `theta` is laminar, the projectors `P^{V_b}_{lambda^(b)}` commute
pairwise (CVZ Lemma 3.2). If `prod_b P^{V_b}_{lambda^(b)} T^{tensor n} != 0`,
then each factor individually is nonzero on `T^{tensor n}`. Since
`T in W_b tensor V_{b^c}` with `dim W_b=r_b`, a nonzero Schur-Weyl isotypic
component requires `ell(lambda^(b)) <= r_b`, so
`H(lambda^(b)/n) <= log2 r_b`. Therefore `E^theta(T) <= sum_b theta(b) log2 r_b
= E_theta(T)`. CVZ Theorem 3.24 gives `E^theta >= E_theta`, hence equality. ∎

*Alternative citation for the upper bound:* BCFLN26 Proposition 3.2 gives
`E_theta <= E^theta <= M^theta = sum_b theta_b log2 r_b` for laminar `theta`.

*Exact certificates (`results.json: tensor_catalog`, `laminar_tlq_extension`).*

| pair | dims | canonical-mask ranks `[1,3,5,7,9,11,13]` (or k=3 `[1,3,5]`) | flat | norm² A/B |
|---|---|---|---|---|
| `Delta_4/M_2` | `4^3` | `[4,4,4]` | `1/4` | `4 / 8` |
| `OA_plus/OA_minus` | `4^4` | `[4,16,16,4,16,4,4]` | `1/4` on 1\|3, `1/16` on 2\|2 | `16 / 16` |
| `T1_m1/T2_m1` | `(8,4,4,2)` | `[8,8,8,2,4,4,4]` | `1/r` | `16 / 8` |
| `T1_m2/T2_m2` | `(16,4,4,2,2)` | `[16,16,16,4,8,8,8,2,8,8,8,2,4,4,4]` | `1/r` | `32 / 16` |

All four pairs are balanced and have identical complete labelled bipartition
profiles. Normalized charpolys (computed for degrees `<=8`): `Delta_4/M_2`
singleton `t^4 - t^3 + 3t^2/8 - t/16 + 1/256`; `OA` singleton same degree-4
polynomial; `D4/Q8` and `T1/T2` singleton `t^8 - t^7 + 7t^6/16 - 7t^5/64 +
35t^4/2048 - 7t^3/4096 + 7t^2/65536 - t/262144 + 1/16777216`. Larger cuts are
certified flat via `G^2=(tr/rank)G`, which determines the charpoly
`t^{D-r}(t-1/r)^r`.

---

## 3. Theorem 2 — maximal-rank flat evaluation for all `theta` (crossing allowed)

**Theorem 2.** Let `T` be a nonzero complex `k`-party tensor with flattening
ranks `r_b`. Assume maximal rank: `r_b = min(dim V_b, dim V_{b^c})` for every
nontrivial bipartition `b`. Then for **every** `theta in P(B)` (crossing
included, in any product order):

```
E^theta(T) = E_theta(T) = sum_b theta(b) log2 r_b.
```

*Proof.* For every `b`, the projection `P^{V_b}_{lambda} = P^{V_S}_{lambda}
P^{V_{[k]}}_{(n)}` has image inside the Schur-Weyl summand
`S_lambda(V_S) tensor V_{S^c}^{tensor n}` (with the symmetric projection for
the complement). If the ordered product of projectors applied to `T^{tensor n}`
is nonzero, every intermediate vector is nonzero, so for each factor
`ell(lambda^(b)) <= dim V_S`; by the symmetry of the bipartition also
`ell(lambda^(b)) <= dim V_{S^c}`. Hence
`ell(lambda^(b)) <= min(dim V_S, dim V_{S^c}) = r_b`, so
`H(lambda^(b)/n) <= log2 r_b`. This bound does not require commutativity, only
that each factor's output is nonzero. Summing gives
`E^theta <= sum_b theta_b log2 r_b = E_theta <= E^theta` (last inequality CVZ
Theorem 3.24); equality follows. ∎

**Applications (exact):**
- `OA/AME(4,4)` phase pair `T_+` (all coefficients `+1`) and `T_-` (one phase
  `-1` at `(0,0)`): all cuts maximal rank `4` on `1|3` and `16` on `2|2`.
  Values: uniform over 7 bipartitions exponent `(4*2+3*4)/7 = 20/7`; uniform
  over the three crossing pair cuts exponent `4`; singleton-uniform exponent
  `2`; single `AB|CD` exponent `4`. Both tensors agree, so every upper/lower
  quantum functional (crossing or laminar) is blind on this non-LU pair.
- `Delta_4/M_2`: all cuts maximal rank `4`; every sampled `theta` gives
  exponent `2`, value `4`.

*Scope sharpness:* the maximal-rank hypothesis cannot be dropped for crossing
`theta`: `U_2^4` is flat (all cut ranks `2`) but not maximal on pair cuts
(`min dim = 4`), and Theorem 3 shows `E^theta > M^theta` for crossing `theta`.

---

## 4. Theorem 3 — non-laminar upper quantum functionals are not spectral points

**Theorem 3 (exact certificate; BCFLN26 Claim D.3 / Remark D.4).** Let
`T=U_2^4=<2>_4 in (C^2)^{tensor 4}`, `n=4`,
`lambda^{AB}=(2,1,1)` (`ell=3`, `H(1/2,1/4,1/4)=3/2`) and
`lambda^{BC}=(2,2)` (`ell=2`, `H(1/2,1/2)=1`). Then:

1. `P^{AB}_{(2,1,1)} P^{BC}_{(2,2)} T^{tensor 4} != 0`; the vector has support
   `16 -> 36 -> 384` entries and norm² `1/4` after global symmetrization.
2. `P^{BC}_{(2,2)} P^{AB}_{(2,1,1)} T^{tensor 4} = 0` (the `AB` flattening
   rank of `U_2^4` is `2 < ell=3`).
3. For `theta=(1/2,1/2)` on `AB|CD` and `BC|AD`:
   `E^theta(U_2^4) >= (1/2)(3/2)+(1/2)(1)=5/4`, while
   `M^theta(U_2^4)=log2(2)=1`; hence `E^theta > M^theta` and
   `F^theta(U_2^4) >= 2^(5/4) > 2 = F^theta(<2>_4)`.

Thus the non-laminar upper quantum functional is order-dependent (CVZ Remark
3.4), violates normalization on the unit 4-tensor, and exceeds the rank bound;
under the natural fixed ordering it is **not a universal spectral point**.
Conversely, for laminar `theta`, BCFLN26 Proposition 3.2 gives
`E_theta <= E^theta <= M^theta`; the laminar hypothesis is sharp.

*Exact projectors:* built from the `S_4` character formula
`P_lambda = (dim Specht_lambda / 4!) sum_{sigma in S_4} chi_lambda(sigma)
rho(sigma)` with the exact `S_4` character table. Diagnostics: both
`P_{(2,2)}` and `P_{(2,1,1)}` are idempotent; traces `40 = 2*dim S_{(2,2)}(C^4)`
and `45 = 3*dim S_{(2,1,1)}(C^4)`. (`results.json:
nonlaminar_unit_excess`.)

---

## 5. Theorem 4 — support/edge functionals over `Q`

**Theorem 4.** Let `T` be a `k`-mode tensor over `Q` (or a subfield `F` of `C`
containing the coefficients) which is flat, with singleton flattening ranks
`r_i`, and let `theta` be a probability distribution on the modes. Then the
Strassen upper support functional satisfies

```
zeta^theta(T) = prod_{i=1}^k r_i^{theta_i}.
```

The same holds for every three-mode grouping `M_p(T)` and every ALP edge
parameter `theta in Theta_{(kappa)}` (edge of the 3-mode simplex); in
particular `zeta^theta(M_p(T)) = prod_{i=1}^3 r_i^{theta_i}` for the grouped
mode ranks.

*Proof.*
(-) **Lower bound over `C`.** The upper support functional is submultiplicative
(CVZ Theorem 2.4(3)): with `a_n = rho^theta(T^{tensor n})`,
`a_{n+m} <= a_n + a_m`, so Fekete gives `rho^theta(T) >= lim_n a_n/n`. CVZ
Theorem 3.35 identifies `lim_n a_n/n = E^theta(T)`. For singleton `theta` and
flat `T`, Theorem 1 gives `E^theta(T)=sum_i theta_i log2 r_i`, so
`zeta^theta_C(T) >= prod_i r_i^{theta_i}`.
(-) **Upper bound over `F`.** For each mode `i`, let `M_i` be the massing of
the `i`-flattening matrix (rows indexed by mode `i`). Fraction-free exact row
operations produce an invertible integer matrix `P_i` with `P_i M_i` having
exactly `r_i` nonzero rows. Applying `P_i` on mode `i` for all `i` gives a
tensor `T'` whose support projection onto mode `i` has size at most `r_i`
(more precisely exactly `r_i` in the certified catalogue). For every
distribution `P` on `supp T'`, `H(P_i) <= log2 r_i`, hence
`H_theta(supp T') <= sum_i theta_i log2 r_i` and
`zeta^theta_F(T) <= prod_i r_i^{theta_i}`.
(-) **Field comparison.** Every `F`-basis is a `C`-basis with the same support
monomials, so `zeta^theta_F(T) >= zeta^theta_C(T)`. Combined with the upper
bound, equality holds over `F`. ∎

*Exact certificates (`results.json: support_flat_evaluation`).* For every
catalogue flat tensor and every 4-mode singleton functional and all six
three-mode pair-merge groupings (plus the identity `k=3` grouping), the code
constructs `P_i` exactly, verifies `rank(P_i)=dim P_i`, verifies
`rank_equals_singleton_rank`, verifies the adapted support-projection sizes are
`<= r_i`, and checks the exponent samples. Grouped rank triples:
`OA/AME` all six `[16,4,4]`; `T1/T2` `[8,4,2], [8,4,2], [4,4,4], [4,8,2],
[8,8,4], [8,8,4]`; `Delta_4/M_2` `[4,4,4]`.

*Field scope.* The exact equality is proved over `Q` and subfields of `C`.
For positive characteristic we only cite ALP26 Theorem 1.1/Corollary 8.7
(universality of edge functionals over every field); the field-comparison lower
bound is not claimed there.

---

## 6. Theorem 5 — grouping construction and spectral-point axioms

**Theorem 5.** Let `F` be a universal spectral point on `ell`-tensors and let
`p = {S_1,...,S_ell}` be a set partition of `[k]`. Define
`(grp_p F)(T) = F(M_p(T))`, where `M_p` merges the legs in each block `S_i`
(i.e. treats `T` as an `ell`-tensor in
`bigotimes_{i=1}^ell (bigotimes_{j in S_i} V_j)`). Then `grp_p F` is a
universal spectral point on `k`-tensors.

*Proof of axioms.*
- **Monotonicity.** If `S = (bigotimes_{j=1}^k A_j)T`, then
  `M_p(S) = (bigotimes_{i=1}^ell (bigotimes_{j in S_i} A_j)) M_p(T)`, a
  restriction of `M_p(T)`; so `grp_p F(S) <= grp_p F(T)`.
- **Multiplicativity.** The canonical isomorphism
  `bigotimes_{j in S_i}(V_j tensor V'_j) ~= (bigotimes_{j in S_i} V_j) tensor
  (bigotimes_{j in S_i} V'_j)` gives
  `M_p(T tensor S) = M_p(T) tensor M_p(S)` up to the canonical block-coordinate
  permutation; a coordinate permutation is a restriction isomorphism in both
  directions, so `F` is invariant and multiplicativity follows.
- **Normalization.** `M_p(<r>_k)` is supported on the `r` product basis vectors
  `bigotimes_{j in S_i} e_a` in each block. The linear map
  `L: bigotimes_{j in S_1} V_j -> C^r` sending these `r` vectors to the
  standard basis and the rest to `0` satisfies `(L tensor I)M_p(<r>_k)=<r>_ell`;
  the inclusion `J: C^r -> bigotimes_{j in S_1} V_j` sending `e_a` to that
  product vector satisfies `(J tensor I)<r>_ell = M_p(<r>_k)`. Both directions
  are restrictions, so `F(M_p(<r>_k))=F(<r>_ell)=r`.
- **Additivity.** The direct-sum tensor `T direct-sum S` has support only on
  pure-summand coordinates of the block spaces. The projection `R_i` of
  `bigotimes_{j in S_i}(V_j direct-sum V'_j)` onto the two pure summands
  `(bigotimes V_j) direct-sum (bigotimes V'_j)` kills cross terms and maps
  `M_p(T direct-sum S)` to `M_p(T) direct-sum M_p(S)`; the inclusion `E_i` in
  the other direction satisfies `(tensor E_i)(M_p(T) direct-sum M_p(S)) =
  M_p(T direct-sum S)`. Hence both are restrictions of each other and
  `grp_p F(T direct-sum S) = F(M_p(T))+F(M_p(S)) = grp_p F(T)+grp_p F(S)`. ∎

*Exact certificates (`results.json: grouping_axioms`):* `L,J` for `r=2`,
blocks `AB|C|D`; `R1,E1` (5x9 and 9x5) for `T=Delta_2^4` and
`S=<1>_4`; multiplicativity reorder permutation; monotonicity with explicit
`2x2` local maps. All four certificates pass.

*Consequence.* A grouped CVZ quantum functional is a universal spectral point;
on a flat tensor the merged tensor has flat cuts corresponding to unions of
blocks, with the original cut ranks, so Theorem 1 determines its value; hence
all grouped quantum functionals are blind on flat matched-B pairs.

---

## 7. Theorem 6 — D4/Q8 exact unitary equivalence and all-spectral-point blindness

**Theorem 6.** Let `T_D4, T_Q8` be the four-party group tensors of `D4` and
`Q8` (support `{(a,b,c,inv(abc))}`, `512` unit entries, dims `8^4`). Then:

1. `D4` and `Q8` satisfy the group axioms; both tensors are balanced, norm²
   `512`, and have identical complete labelled profiles: ranks `8` on masks
   `1,3,7,9,11,13` flat `1/8`; rank `20` on mask `5` (`AC|BD`) and not flat.
2. Over `Q(sqrt(2),i)`, the Fourier unitaries `U_D4,U_Q8` and
   `U = U_Q8^dagger U_D4` are unitary, and `(U tensor U tensor U tensor U)T_D4
   = T_Q8` on all `512` entries.
3. Hence `T_D4,T_Q8` are locally unitary (a fortiori `GL`) equivalent. Every
   universal spectral point `F` is monotone under restriction in both
   directions, so `F(T_D4)=F(T_Q8)`; in particular every crossing upper
   quantum functional `F^theta` is equal on them (CVZ Lemma 3.6).

*Note.* The `AC|BD` marginal has rank `20` and is not flat, so Theorem 1 does
not apply to D4/Q8 as a whole; the LU equivalence settles the pair
unconditionally and for all spectral points.

---

## 8. Theorem 7 — laminar/T_lq extension no-go and the `T1_m/T2_m` family

**Theorem 7.** For every `m>=1` let `n=m+3`,
`T1_m = M_2(A1,B,C) tensor Bell(A2,D1) tensor ... tensor Bell(A_{m+1},D_m)` and
`T2_m = Delta_4(A1,B,C) tensor Bell(A2,D1) tensor ... tensor Bell(A_{m+1},D_m)`,
with `A=A1 tensor ... tensor A_{m+1}`. Then:

1. Every cut `S` is flat, with rank
   `r(S) = r0(S) * 2^{#{r in {1..m}: A and D_r separated}}`, where
   `r0(S)=1` if `A,B,C` lie on one side of `S` and `r0(S)=4` otherwise.
   In particular `T1_m` and `T2_m` have identical complete labelled profiles.
2. Both lie in `T_lq`; for every laminar `theta`,
   `F^theta(T1_m)=F^theta(T2_m)=prod_b r_b^{theta_b}`.
3. Every universal spectral point `F in X(T^k)` extending a laminar quantum
   functional from `T_lq` (BCFLN26 Proposition 4.3, via Strassen 1988
   Proposition 3.3 / WZ Theorem 4.16) satisfies
   `F(T1_m)=F(T2_m)=prod_b r_b^{theta_b}` for every `m>=1`.

*Proof of (1).* The Kronecker product factorizes the flattening matrix across
a cut into tensor factors: `M_2` and `Delta_4` contribute rank `4` if their
three parties are separated and `1` otherwise; each `Bell(A_{r+2},D_r)` factor
contributes `2` if the cut separates its endpoints and `1` otherwise. Rank
multiplicativity gives the formula. For flatness: each factor's cut Gram
matrix is a scalar multiple of a projector (`Bell` pure EPR, `Delta_4` and
`M_2` verified on all cuts); the Gram of a Kronecker product is the Kronecker
product of the Grams, hence a scalar multiple of a projector; normalized
eigenvalue is `1/prod r_i = 1/r(S)`. ∎

*Membership in `T_lq`.* `T1_m` is the weighted graph tensor of the triangle on
`A,B,C` (edge weight `2`) with `m` pendant `Bell` edges `A-D_r`; graph tensors
lie in `T_lq` (BCFLN26 Section 1.2, Proposition 4.12 combined with Proposition
4.2). `T2_m` is the Kronecker product of the embedded unit tensors `U_4^3` and
`m` copies of `U_2^2`; embedded unit tensors and the semiring property are
BCFLN26 Theorem 4.6 and Proposition 4.2. The flat-cut lemma then gives
`F^theta=F_theta=prod_b r_b^{theta_b}` for every laminar `theta`.

*Exact certificates (`results.json: laminar_tlq_extension`):* `m=1,2` complete
profiles, flatness, balancedness, cut-rank formula, and laminar sample
exponents (`m=1`: singleton-uniform `2`, `{A,AB}` `3`; `m=2`: `2` and `4`).
Combinatorics: `k=4` 7 bipartitions, 3 crossing pairs, 64/64 subsets; `k=5`
counts also enumerated.

*Scope.* This is a no-go for laminar quantum functionals and their universal
extensions from `T_lq`, not for arbitrary spectral points outside `T_lq`.

---

## 9. Theorem 8, Theorem 9, and the open ledger

### 9.1 Theorem 8 — ALP higher-mode witness (external dependency)

ALP26 Corollary 1.8/Theorem 3.9 characterizes asymptotic multilinear
commutative rank `ACR_{1,2}` as a minimization of spectral points. Theorem 3.22
(Proposition 1.9) proves that there exists a spectral point `phi in Z\Q` needed
for `ACR_{1,2}`, not among quantum functionals even after grouping modes, using
`ACR_{1,2}(T_{p,q}) = min_{rho in [0,1]} 2(p^rho + q^{1-rho})` and
`min_{phi in Z cap Q} phi(T_{p,q}) = 2(sqrt(p)+sqrt(q))` for
`min(p,q) > 2(sqrt(p)+sqrt(q))` and `p != q`.

Exact integer certificate: choose `p=3^12=531441`, `q=2^12=4096`. Then
`sqrt(p)=729`, `sqrt(q)=64`, `min(p,q)=4096 > 1586 = 2(729+64)`. At
`rho=1/3`: `p^{1/3}=3^4=81`, `q^{2/3}=2^8=256`, and
`2(81+256)=674 < 1586`. Hence the strict gap is certified arithmetically.
**Dependency/scope:** the existence of `phi` and the displayed formulas are
cited from ALP26 (unrefereed FOCS 2026 preprint), not reproved here; this is an
existence and minimization-set separation only. No explicit spectral point,
no value on a matched-B pair, and no `omega>2` claim follows.

### 9.2 Theorem 9 — named subclass QG4 no-go

**Definition QG4.** The set of universal spectral points on 4-tensors generated
from: (i) CVZ quantum functionals (all lower; upper for singleton or laminar
support), (ii) Strassen/ALP upper support and edge functionals (over `C`, and
over `Q` on flat tensors), (iii) all groupings of any of these, (iv) all
Strassen/WZ universal extensions from `T_lq` of laminar quantum functionals.

**Theorem 9.** Every point in QG4 is blind on `Delta_4/M_2`,
`OA/AME(4,4) T_+/T_-`, `D4/Q8`, and `T1_m/T2_m` (`m>=1`). Exact values:

| pair | probe | exponent | value |
|---|---|---|---|
| `Delta_4/M_2` | uniform over 3 bipartitions | `2` | `4` |
| `OA_plus/OA_minus` | uniform over 7 bipartitions | `20/7` | `2^(20/7)` |
| `OA_plus/OA_minus` | uniform over 3 crossing pair cuts | `4` | `16` |
| `T1_m1/T2_m1` | uniform over 7 bipartitions | `16/7` | `2^(16/7)` |
| `T1_m2/T2_m2` | uniform over 15 bipartitions | `8/3` | `2^(8/3)` |
| `D4/Q8` | all spectral points via LU equivalence | — | equal |

*Proof.* Combine Theorems 1, 2, 4, 5, 6, 7. The named subclass is blind;
outside QG4 nothing is claimed.

*Conditional links (labelled).* A universal spectral point separates
`Delta_4` and `M_2` iff `Q_tilde(M_2)<4` or `R_tilde(M_2)>4`, equivalently
`omega>2` (open; prior lane `R17SPECTRAL-05`). The rank gap
`R(T2_m1)=8 < R(T1_m1)` (prior lane `R17FOUR-03`) is not a spectral separation.

### 9.3 Open ledger (honest negative findings preserved)

1. No unconditional universal spectral point separating any declared flat
   matched-B pair is constructed in this lane.
2. `omega>2` remains open; `Delta_4/M_2` separator existence is equivalent to
   it.
3. Whether a spectral point outside QG4 separates any of the pairs is open.
4. Non-laminar upper quantum functionals are not normalized/spectral under the
   natural ordering (exact certificate); whether any exotic ordering or
   different construction yields a crossing spectral point extending laminar
   values is open.
5. Whether `T1_m,T2_m` are spectrally separated is open despite their exact
   rank gap.
6. Whether the ALP higher-mode point (Theorem 3.22) can be made explicit with
   an exact matched-B evaluation is open.
7. Complete classification of universal spectral points on 4-tensors is open.

**Finite caps.** 11 catalogue tensors; projectors `n=4,D=4`; max block side
64; theta denominators `3,4,7`; adapted-basis certificates for the declared
catalogue and all 6 three-way pair merges. All bounded computations certify
finite algebra/orderings only.

---

## 10. Sources with exact versions, URLs, theorem numbers

1. **M. Christandl, P. Vrana, J. Zuiddam**, *Universal points in the asymptotic
   spectrum of tensors*, arXiv:1709.07851v3 (26 May 2018); J. Amer. Math. Soc.
   36(1) (2023) 31–79, DOI 10.1090/jams/996. <https://arxiv.org/abs/1709.07851>.
   Used: Definition 2.3 (upper support), Theorem 2.4 (additivity,
   submultiplicativity), Lemma 3.2 (commuting projectors), Definition 3.3
   (upper quantum functional), Theorem 3.5 (subadditivity/submultiplicativity),
   Lemma 3.6 (restriction monotonicity for all `theta`), Definition 3.14
   (noncrossing), Definition 3.15/3.16 (lower functional), Theorem 3.19(5)
   (dimension upper bound), Theorem 3.24 (`E_theta <= E^theta`), Theorem 3.30
   / Corollary 3.31 (singleton coincidence/spectral), Definition 3.32, Theorem
   3.34, Theorem 3.35 (regularized upper support = upper quantum).
2. **P. Vrana, J. Zuiddam**, *The asymptotic spectrum of tensors is connected*,
   arXiv:2611.34664v1 (25 Nov 2026). <https://arxiv.org/abs/2611.34664>.
   Used: Theorem 1.3 (Theorem 2.10, interpolation), Theorem 1.9 (Theorem 6.8,
   non-crossing upper quantum functionals are spectral points), Theorem 6.6,
   Lemma 6.7, Proposition 6.14, Sections 6.2–6.3.
3. **N. Botero, M. Christandl, T. C. Fraser, I. Leigh, H. Nieuwboer**, *On
   quantum functionals for higher-order tensors*, arXiv:2604.18283v2
   (18 Sep 2026). <https://arxiv.org/abs/2604.18283>.
   Used: Definition 2.12/2.15, Proposition 3.2 (`E_theta <= E^theta <= M^theta`
   for laminar), Theorem 3.1/3.14 (upper/lower separation; lower not spectral),
   Definition 4.1 (`T_lq`), Proposition 4.2 (`T_lq` sub-semiring),
   Proposition 4.3 (Strassen/WZ extension), Remark 4.5 (AME/determinant in
   `T_lq`), Theorem 4.6 (embeddings), Proposition 4.12 (laminar functionals on
   embeddings), Claim D.3 (`U_2^4` non-normalization for non-laminar), Remark
   D.4 (order dependence), footnote 6 (grouping), footnote 7 (ordering).
4. **J. Alman, B. Li, K. Pratt**, *The edge of the asymptotic spectrum of
   tensors*, arXiv:2604.01386v2 (27 Sep 2026), FOCS 2026.
   <https://arxiv.org/abs/2604.01386>.
   Used: Theorem 1.1/Corollary 8.7 (edge functionals universal over every
   field), Theorem 1.2/Corollary 8.8 (HN formula), Theorem 1.5/Corollary 8.9,
   Theorem 1.6/Corollary 8.10, Proposition 2.3 (`gamma(phi)`), Fact 2.5,
   Proposition 8.1, Proposition 8.13, Proposition 1.9/Theorem 3.22
   (higher-mode points beyond grouped quantum), Corollary 1.8, Theorem 3.9.
5. **K. Sakabe, M. L. Doğan, M. Walter**, *Strassen's support functionals
   coincide with the quantum functionals*, arXiv:2601.21553v2 (2026),
   FOCS 2026. <https://arxiv.org/abs/2601.21553>. Used: Theorem I.1
   (`zeta^theta = F_theta` over `C`), corroborating Theorem 4.
6. **V. Strassen**, *The asymptotic spectrum of tensors*, J. Reine Angew.
   Math. 384 (1988) 102–152, Proposition 3.3; **A. Wigderson, J. Zuiddam**,
   *Asymptotic spectra: theory, applications and extensions*, Theorem 4.16
   (as cited in BCFLN26 Proposition 4.3): existence of universal spectral
   extensions from a sub-semiring.
7. **Houlberg caution.** Houlberg, Zenodo DOI 10.5281/zenodo.25205987,
   v1.1.0 (14 Dec 2026) is an AI-authored, unrefereed packet; no claim in this
   lane relies on it.

### Novelty comparison with sibling lanes

- `round17_spectral` proved balanced constancy of CVZ quantum functionals on
  tripartite balanced tensors, edge-rigidity, diagonal-pair criteria, and
  graph-tensor reconstruction. This lane adds: 4-party flat-cut evaluation for
  all laminar `theta` and maximal-rank crossing `theta`, exact non-laminar
  counterexample, support/edge evaluation over `Q`, grouping axioms, exact
  D4/Q8 unitary verification, and the QG4 no-go package.
- `round17_regular` constructed the D4/Q8 unitary witness, the OA/AME(4,4)
  obstruction and `M^∞` results. This lane reproduces the exact D4/Q8 unitary
  and extends the OA/AME obstruction from CVZ lower functionals to all
  upper/lower quantum functionals (all `theta`, crossing included) and to all
  grouped support/edge functionals over `Q`.
- `round17_fourparty` and its audit produced `T1_m/T2_m` for `m=1` (and
  general-`m` rank formula) and the laminar flat-cut lemma in the audit. This
  lane adds exact `m=2` profiles, the exact grouped/support evaluations, the
  grouping axioms, the `T_lq` extension no-go, and the non-laminar exact
  certificate.
- `round17_functionals` proved cut-span determination and `omega>2`
  conditional equivalences; this lane is consistent with those and does not
  duplicate the `omega>2` equivalence machinery.
