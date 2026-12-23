# Round-17 lane `realize` — spectral points and finite-metric GP1–GP7 prices

Owner `round17-realize` · round 17 · claim prefix `R17REAL-`.

## Theorem 1 — pair-restriction power formula

Let `F` be a spectral point on `J={0,1,2}`. For each pair `S={a,b}`, define
`e_S = log_2 F(iota_S Delta_S(2)) in [0,1]` (geoexist Proposition 1). For
every two-party tensor `M` of rank `r>=1`, `M` and `Delta_S(r)` are mutually
restrictable under `GL(V_a) x GL(V_b)` (rank normal form). Monotonicity of `F`
gives `F(iota_S M) = F(iota_S Delta_S(r))`, and geoexist Proposition 1(3)
gives `F(iota_S Delta_S(q)) = q^{e_S}` for all integers `q>=1`. Therefore

`F(iota_S M) = rank(M)^{e_S}`.

Writing `d_ab=e_{{a,b}}`, the inequalities `E_ab(2) <= E_ac(2) tensor E_cb(2)`
and `Delta_J(2) <= E_ab(2) tensor E_bc(2)` give respectively the triangle
inequality `d_ab <= d_ac + d_cb` and `d_ab+d_bc >= 1`; hence `d` is a
nondegenerate-on-J pseudometric (sum of all three pair deltas >=3/2) with
positive diameter.

## Theorem 2 — every 3-party spectral point realizes a GP1–GP7 price

Let `X={0,1,2}` with pseudometric `d_ab=e_ab` (scale `L=1`; homothety permits
any `L>0`). Define `delta_X({i})=0`, `delta_X({a,b})=e_ab`,
`delta_X(J)=1`, `F_J=F`, and `F_{ab}=rank` (the unique normalized 2-party
spectral point). For a tensor placed with used site set `S`:

- `H(T;phi_J) = log_2 F(T)` when `S=J`;
- `H(T;phi_{ab}) = d_ab log_2 rank(T)` when `S={a,b}` and `d_ab>0`;
- `H=0` on singleton used sets and zero-diameter pairs.

Then GP1–GP7 hold:

- **GP1:** for `E_ab(q)` placed on `{a,b}`, `H=d_ab log_2 q` (including
  `d_ab=0`, where both sides are 0).
- **GP2/GP3 compatibility:** for a pair tensor `M` padded by a trivial third
  leg, `F_J(iota_{ab} M)=rank(M)^{e_ab}`, so full-set price equals pair
  price; singleton padded tensors are rank-one (`F=1`, delta 0).
- **GP4:** `F_J=F` and `F_{ab}=rank` are normalized spectral points.
- **GP5:** `F(T^{tensor m})=F(T)^m` and rank multiplicativity give
  `H(T^{tensor m})=m H(T)`; homothety scales all distances and prices.
- **GP6:** spectral-point additivity gives `F(sum_i T_i)=sum_i F(T_i)`;
  matrix rank is additive under direct sums; hence the specified
  factorization satisfies the ordinary-sum identity (a fortiori the bound).
- **GP7:** geoexist Theorem 9 proves transport for every spectral space
  satisfying GP2–GP4 + tensor multiplicativity; the present data satisfy those
  hypotheses.

**GP8/Euclidean mean-width refinement.** For a 3-point Euclidean triangle
with side lengths `d_ab`, `W=(d_01+d_02+d_12)/2`; GP8 requires
`delta_X(J)=1=W`, i.e. the perimeter identity `e_01+e_02+e_12=2`. If the
identity fails, the finite star/tripod metric still satisfies GP1–GP7 but
GP8 (optional geometry axiom) is not claimed: one may realize the three sites
as leaves of the 4-point star/tripod with center `o`, distances
`d(o,i)=p_i=(d_{ij}+d_{ik}-d_{jk})/2` (with `j,k` the other two leaves), and
`d(i,j)=p_i+p_j=d_{ij}`; the 4-point star with positive legs is non-planar
Euclidean (geoexist Cayley-Menger determinant `-32`), so GP8 is optional and
not imposed. CVZ quantum functionals satisfy the perimeter identity exactly.

## Theorem 3 — converse and separation equivalence

Conversely, any price satisfying GP1–GP7 on a finite nondegenerate 3-point
space (not all pair distances zero; a zero metric collapses to one site where
GP2 forces price 0) with full used site set `J` has, by GP3, a spectral point
`F_J` with
`H(T;phi_J)=delta_X(J) log_2 F_J(T)` and `F_J` normalized on unit tensors.
Hence for two 3-party tensors `T,S`:

```
exists GP1-GP7 finite-metric geometric-price separator
  <=> exists universal spectral point F on 3 parties with F(T) != F(S)
```

(with the caveat that the forward direction obtains a separator on the
spectral point's own induced pseudometric, and optional GP8 additionally
requires the perimeter identity). This is a determination theorem: the full
spectral-point problem on 3 parties is exactly the GP1–GP7 finite-metric price
problem; no extra geometric slack exists at this level.

## Theorem 4 — conditional balanced `Delta_4/M_2` equivalence

Given the standard Strassen facts `Q~(M_2)=4` and `R~(M_2)=2^omega`, and
`F(Delta_4)=4` for every spectral point:

- if a GP1–GP7 geometric-price separator for `Delta_4,M_2` exists, its
  full-set spectral point satisfies `F_J(M_2)!=4=F_J(Delta_4)`. Since
  `F_J(M_2)>=Q~(M_2)=4`, this forces `F_J(M_2)>4`, hence
  `R~(M_2)=2^omega>4`, i.e. `omega>2`;
- conversely, if `omega>2`, `R~(M_2)=max_F F(M_2)>4`; some spectral point
  `F` has `F(M_2)>4=F(Delta_4)`. Theorem 2 realizes a GP1–GP7 finite-metric
  price with full-set gap `log_2(F(M_2)/4)>0`.

Thus **existence of a GP1–GP7 finite-metric balanced matched-`B`
geometric-price separator for `Delta_4,M_2` is equivalent to `omega>2`**
(conditional only on the cited Strassen facts; `omega>2` is open). Optional
GP8 is not claimed unless the pair-delta perimeter identity holds.

## Theorem 5 — conditional balanced `Y_3/U_3` separator

`R~(U_3)` is **open** in `[3,3.931)` (flattening lower 3; Alman-Li CCC 2026
Thm 1.3 upper; exact rank 4 only gives <=4). CHL Theorem 1.1's
`border rank(T_cw,2^{boxtimes 2})=16` is an upper constraint on the
submultiplicative border-rank limit and is **not** a lower bound `R~>=4`.
The open equality `R~(cw_2)=3` implies `omega=2` (CW90 §11/Alman-Li Thm 1.2).
Therefore `omega>2` implies `R~(U_3)>3`. Since `R~=max_F F`, some universal
spectral point `F` has `F(U_3)>3=F(Y_3)` (as `Y_3=Delta_3` is the unit tensor
`<3>`). Theorem 2 then yields a GP1–GP7 finite-metric balanced matched-`B`
geometric-price separator for `Y_3,U_3`.

This implication is **conditional on the open statement `omega>2`**; no
unconditioning is claimed. Conversely, a spectral point separator would imply
`R~(U_3)>3`; whether that implies `omega>2` is not established here.

## Scope

- Finite-metric GP1–GP7 class only; GP8 Euclidean mean-width refinement needs
  the explicit perimeter identity.
- No explicit universal spectral point is constructed; Theorems 4–5 use the
  existence of maximizers/separating points from Strassen duality plus the
  named open hypotheses.
- Does not construct a source-Euclidean `P_E` price; does not prove
  `omega>2`; does not eliminate local filtering for the `D_2/U_2` pair
  (`D_2~GHZ_3`). The conditional `Delta_4/M_2` and `Y_3/U_3` pairs are
  balanced/intrinsic.
- Exact finite checks in `data/results.json` verify the pair pseudometric
  sample arithmetic, matrix-rank block additivity, GP8 perimeter threshold,
  the `omega` equivalence algebra, the corrected CW asymptotic-rank scope and
  the balanced rank arithmetic. They support the symbolic proof only.

## Sources

- J. Alman and B. Li, *Asymptotic Rank Speedup Theorems, Revisited*,
  arXiv:2605.21738v2 (2026-09-23; CCC 2026), URL
  <https://arxiv.org/abs/2605.21738>, Theorems 1.2/1.3 and Table 1.



- A. Conner, H. Huang, J. M. Landsberg (CHL), *Bad and good news for
  Strassen's laser method: Border rank of the 3x3 permanent and strict
  submultiplicativity*, arXiv:2009.11391v1 (2020-09-23), URL
  <https://arxiv.org/abs/2009.11391>, Theorem 1.1 (border rank square 16, not
  asymptotic-rank lower bound).



- V. Strassen, *Relative bilinear complexity and matrix multiplication* (1987),
  *The asymptotic spectrum of tensors* (1988), *Degeneration and complexity of
  bilinear maps* (1991); M. Christandl, P. Vrana and J. Zuiddam (CVZ),
  *Universal points in the asymptotic spectrum of tensors*,
  arXiv:1709.07851v3 (2018-05-26), URL <https://arxiv.org/abs/1709.07851>,
  Proposition 1.6 (`Q~=min`, `R~=max`); Alman-Li references for `Q~(M_2)=4`
  and `R~(M_2)=2^omega`; geoexist lane Proposition 1/Theorem 6/9 (parsed as
  data, no import).
