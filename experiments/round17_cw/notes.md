# Round-17 lane `cw`: small Coppersmith–Winograd tensor theory and `U_d` equivalence

Owner `round17-cw`; claim prefix `R17CW-`; lane directory
`experiments/round17_cw/`; tests `tests/test_round17_cw.py`.
All central arithmetic is exact (integers, `Fraction`, exact `Q(i)` pairs,
exact rational polynomials in `eps`, exact RREF over `Q`). No floating point,
randomness or wall-clock value enters `data/results.json` or `manifest.json`.
Decimal approximations below are illustrative only and never enter a claim.

## 0. Definitions and field conventions

Three-party tensors have declared legs `(A, B, C)`; `otimes` is `\otimes`.
For `d >= 2` set `q = d - 1`:

- `U_d = sum_{j=1}^{q} ( |0,j,j> + |j,0,j> + |j,j,0> ) in (Q^d)^{otimes 3}`
  (the Round-16 `U_d`, 0/1 entries).
- `T_{cw,q} = sum_{j=1}^{q} ( a_0 otimes b_j otimes c_j
  + a_j otimes b_0 otimes c_j + a_j otimes b_j otimes c_0 )
  in (C^{q+1})^{otimes 3}` (CGLV 2022 eq. (1)); we prove
  `U_d = T_{cw,d-1}` coefficient-for-coefficient.
- Big tensor `T_{CW,q} = T_{cw,q} + a_0 b_0 c_{q+1} + a_0 b_{q+1} c_0
  + a_{q+1} b_0 c_0 in (C^{q+2})^{otimes 3}` (CGLV 2022 §1.2; CVZ Ex 4.21
  calls the small tensor the easy CW tensor).
- `Y_d = sum_{j=0}^{q} |j,j,j>` (diagonal `d x d x d`).
- `D_d = sqrt(d-1)|000> + sqrt(2) sum_{j=1}^{q} |j,j,j>` (Round-17 brief;
  field `R`; its one-party Gram is `diag(d-1,2,...,2)`).
- `rank R` (exact, field declared), `border rank R_` (degeneration/Zariski
  closure, field declared), `asymptotic rank R~ = lim R(T^{otimes n})^{1/n}`,
  `subrank Q(T) = max{n : <n> <= T}`, `asymptotic subrank Q~`, restriction
  preorder `S <= T` iff `S = (otimes local linear maps) T`.
- Spectral points `phi`: `phi(0)=0`, `phi(<n>)=n`, monotone under restriction,
  multiplicative under `otimes`, additive under direct sum. Consequence used:
  `phi(cT)=phi(T)` for every nonzero scalar `c` (because `<1>` and `c<1>`
  mutually restrict). Hence the CVZ Ex 4.21 normalization `1/sqrt(3q)` does not
  change any spectral-point value.
- Entropies and prices are in bits (`log_2`); `h(1/3) = log_2 3 - 2/3 =
  -1/3 log_2 1/3 - 2/3 log_2 2/3`.

Citation keys used below (full versions/URLs/theorem numbers are in
`data/results.json.literature`):

`CW90` (Coppersmith–Winograd 1990, DOI 10.1016/S0747-7171(08)80013-2);
`CGLV22` (Conner–Gesmundo–Landsberg–Ventura, arXiv:1909.04785v2,
computational complexity 31:1, 2022, DOI 10.1007/s00037-021-00217-y);
`CHL20` (Conner–Huang–Landsberg, arXiv:2009.11391v1);
`CVZ17` (Christandl–Vrana–Zuiddam, arXiv:1709.07851v2; JAMS 36(1) 2023);
`Barriers21` (Christandl–Vrana–Zuiddam, Theory Comput. 17(2) 2021,
DOI 10.4086/toc.2021.v017a002);
`Strassen88/91` (J. Reine Angew. Math. 384/413, DOIs
10.1515/crll.1988.384.102 / 10.1515/crll.1991.413.127);
`BL16` (Bläser–Lysikov, MFCS 2016, LIPIcs 58, 19:1–19:11, DOI
10.4230/LIPIcs.MFCS.2016.19; arXiv:1606.04253v1);
`CCCGW17` (Carlini–Catalisano–Chiantini–Geramita–Woo, arXiv:1506.03176v2);
`LM15` (Landsberg–Michałek, Abelian tensors, arXiv:1504.03732);
`LandsbergBook` (Geometry and Complexity Theory, CUP, prepublication
`simons662.pdf`, §§3.4.9, 5.5.1);
`Kawabe25` (arXiv:2507.13126);
`LO15` (Landsberg–Ottaviani Koszul inequality, Theory Comput. 11 (2015),
DOI 10.4086/toc.2015.v011a011);
`AFG14` (Ambainis–Filmus–Le Gall, arXiv:1411.5414v1);
`OpenAI-Euclidean` (Nov 24, 2026 preprint `prices.tex`, ordinary-sum bound
`eq:price-ordinary-sum`, Round-16 reconstruction).

## 1. Exact identification, W-state, permutations, big/small, symmetries

**Proved (`CW01`, checks `equivalence_checks`, `symmetric_identification_and_d3`).**

1. `U_d = T_{cw,d-1}` exactly (same 3(d-1) coordinates, same amplitudes 1).
   Parameters: CGLV's `q` equals `d-1`; size is `(q+1)^3 = d^3`.
2. `U_2 = |011>+|101>+|110>` is the bit-flipped three-qubit W tensor; the
   local permutation `(i,j,k) -> (1-i,1-j,1-k)` on all three legs maps `U_2`
   to the Barriers form `W = e_{001}+e_{010}+e_{100}`. This is exact over any
   field.
3. Under the symmetric identification `a_j <-> b_j <-> c_j`, the polynomial of
   `U_d` is `P_U(x) = sum_{support} x_i x_j x_k = 3 x_0 (x_1^2+...+x_q^2)`.
   (CGLV eq. (5) writes `T_{cw,q} = a_0(a_1^2+...+a_q^2)` in `S^3 C^{q+1}`;
   the scalar 3 is the polynomial-coefficient conversion factor.)
4. Big vs small: `T_{CW,q}` lies in `(C^{q+2})^{otimes 3}` with flattening
   ranks `(q+2,q+2,q+2)`; `T_{cw,q}` lies in `(C^{q+1})^{otimes 3}` with
   flattening ranks `(q+1,q+1,q+1)`. They are not isomorphic; projecting along
   `e^{[2]}` restricts the big tensor to the small tensor (BL16 §4.1).
5. `U_d` is invariant under all `S_3` permutations of the three parties
   (verified `d=2..5`).
6. Diagonal same-map stabilizer: for `q >= 3` (where `Q = x_1^2+...+x_q^2` is
   irreducible over `C`), `g in GL_d` with `g^{otimes 3} U_d = U_d` must have
   `g(e_0) = alpha e_0`, `g(W) subset W`, and `g_W^T Q g_W = alpha^{-1} Q`
   (block form; dimension `q(q-1)/2 + 1`). For `q = 2`,
   `x_0(x_1^2+x_2^2) = x_0(x_1+i x_2)(x_1-i x_2)` has three linear factors, so
   the stabilizer is conjugate (via the isomorphism below) to monomial matrices
   fixing `x_0 x_1 x_2` up to product-one scalars; it contains extra off-block
   directions not visible in the block ansatz for `q >= 3`. For `q = 1`,
   `diag(alpha,beta)` with `alpha beta^2 = 1`.

## 2. Exact small-case invariants

All values below are exact; fields are declared in the column headers.

| `d` | `q` | flattening rank | exact rank `C` | border rank `R_` | `m(U_d)` | Koszul `rank K_1` | `rank K_1 / binom(d-1,1)` | `Q_C` single-copy | `R~` | `Q~` |
|---|---|---|---|---|---|---|---|---|---|---|
| 2 | 1 | 2 | 3 (any field) | 2 | 1 | 2 | 2 | 1 | 2 | `(27/4)^{1/3}=2^{h(1/3)}` |
| 3 | 2 | 3 | 4 (exact over `C/Q(i)`; `Q`: 4..6) | 4 | 2 | 8 | 4 | 2 | 4 | 3 |
| 4 | 3 | 4 | 5..6 (`q+2`..Waring `2q`) | 5 | 2 | 15 | 5 | 2..4 | 5 | open, `2 <= Q~ <= (243/4)^{1/3}` |
| 5 | 4 | 5 | 6..8 | 6 | 2 | 24 | 6 | 2..5 | 6 | open, `2 <= Q~ <= (432)^{1/3}` |
| 6 | 5 | 6 | 7..10 | 7 | 2 | 35 | 7 | 2..6 | 7 | open |
| general `d>=3` | `q=d-1` | `d` | `d+1 <= rank_C <= 2q` | `d+1=q+2` | 2 | `d^2-1` | `d+1` | `2..d` | `d+1` | `2 <= Q~ <= 3((d-1)/2)^{2/3}` |

Notes: `m(U_d) = min_{u != 0} rank(Tu) = min(2,q)`; `K_1` is the first Koszul
flattening; `K_1` denominator is `binom(d-1,1)=d-1`. The general-d bounds are
proved algebraically (Sections 3–4); the finite table rows `d<=8` are exact
RREF certificates. The exact Waring rank is `2q` for `q>=2` (CCCGW17 Prop 4.4
with `a=1, b=2, n=q`; for `q=1` the binary form `x_0 x_1^2` has Waring rank 3).

**Spectra and entropy (`CW06`,`CW08`).** For every `d>=2`:

- One-party Gram matrix of `U_d`: `diag(d-1, 2, ..., 2)` (all three parties by
  symmetry, off-diagonal entries 0).
- Normalized squared spectrum of `U_d`: `(1/3, 2/(3(d-1)), ..., 2/(3(d-1)))`.
- `D_d` has the same squared amplitudes `diag(d-1, 2, ..., 2)`, hence identical
  one-party Gram and complete labeled bipartition spectrum `B(D_d)=B(U_d)`
  for every `d`. `D_d` is locally equivalent to `Y_d` over `R` by positive
  diagonal scalings `t_0=(d-1)^{-1/6}`, `t_j=2^{-1/6}` (`t_j^3 s_j=1`, with
  `s_0=sqrt(d-1), s_j=sqrt(2)`); `D_3=sqrt(2) Y_3`.
- `Y_d` has Gram `I_d` and uniform normalized spectrum `(1/d,...,1/d)`; it
  coincides with `U_d`/`D_d` spectra iff `d=3`.
- Entropy identity:
  `H(U_d) = (1/3)log_2 3 + (2/3)log_2(3(d-1)/2)
  = (2/3)log_2(d-1) + h(1/3) = log_2 zeta_uniform(U_d)`.
  `H(U_d) < log_2 d` iff `4d^3 > 27(d-1)^2` iff `(d-3)^2(4d-3)>0`, so equality
  only at `d=3`; at `d=2`, `U_2` has spectrum `(1/3,2/3)` with entropy
  `h(1/3)` (exact comparison `2^{3h}=27/4<8=2^3`, i.e. `< 1` bit of `Y_2`).

## 3. Proof details / exact certificates

### 3.1 `U_2`: `rank=3`, `border rank=2` (`CW02`)

`U_2 = e_0 e_1 e_1 + e_1 e_0 e_1 + e_1 e_1 e_0` gives rank `<=3`.
The `A`-slice space is `S = span{E_11, E_01+E_10}`. For `M = alpha E_11 +
beta(E_01+E_10) = [[0,beta],[beta,alpha]]`, `det M = -beta^2`; the only nonzero
rank-one matrix in `S` is on the line `beta=0`. If `U_2` had a concise rank-2
decomposition, its `A`-slice space would be spanned by two independent rank-one
matrices (the two rank-one terms), impossible. This argument is field
independent. Border rank `<=2` is the exact rational identity
`U_2 = lim_{eps->0} eps^{-1}[(e_1+eps e_0)^{otimes 3} - e_1^{otimes 3}]`
(terms: `(e_1+eps e_0)^{otimes 3} = e_1^3 + eps(U_2) + O(eps^2)`); border
rank `>=2` is flattening rank 2.

### 3.2 `U_3`: `U_3 ~ D_{(1,1,1)}` over `Q(i)`, `rank_C=4`, `border rank=4` (`CW03`)

Let `D_{(1,1,1)} = sum_{sigma in S_3} e_{sigma(0)} otimes e_{sigma(1)}
otimes e_{sigma(2)}` (polynomial `6 x_0 x_1 x_2`). With
`M = [[1,0,0],[0,1,i],[0,1,-i]]` (rows: `y_0=x_0, y_1=x_1+i x_2,
y_2=x_1-i x_2`), exact `Q(i)` tensor arithmetic verifies
`(M^T)^{otimes 3} D_{(1,1,1)} = 2 U_3`. Thus `U_3` is locally equivalent over
`C` (indeed `Q(i)`) to the tight tensor `D_{(1,1,1)}`.

Exact rank-4 decomposition over `Q(i)`: using
`24 x y z = sum_{eps_1 eps_2 eps_3 = 1} (eps_1 x + eps_2 y + eps_3 z)^3`
with `y=x_1+i x_2`, `z=x_1-i x_2` and `U_3 = 3 S(x_0(x_1^2+x_2^2))`:

```
L_1 =  x_0 + 2 x_1,   L_2 = x_0 - 2 x_1,
L_3 = -x_0 + 2 i x_2, L_4 = -x_0 - 2 i x_2,
U_3 = (1/8) ( L_1^{otimes 3} + L_2^{otimes 3}
            + L_3^{otimes 3} + L_4^{otimes 3} ).
```

Cross-check: `(0,1,1)` receives `(1/8)(1*2*2 + 1*(-2)*(-2)) = 1`; `(0,2,2)`
receives `(1/8)((-1)(2i)^2 + (-1)(-2i)^2)=1`; all other entries cancel. Hence
`rank_C(U_3) <= 4`; exact border rank `>=4` (Section 3.3) gives
`rank_C(U_3)=4`. Over `Q`, the displayed decomposition is not rational, so only
`4 <= rank_Q(U_3) <= 6` is claimed (`6` from the 3q=6 defining rank-one terms;
the Waring upper bound `2q=4` is over `C`).

### 3.3 General exact border rank `R_(U_d)=d+1` for `d>=3` (`CW04`)

**Lower bound (substitution method).** BL16 Corollary 13: for
`T in U^* otimes V otimes W`, `dim U = n`, `R_(T) >= n - 1 + m(T)` where
`m(T)=min_{u != 0} rank(Tu)`. For `U_d`, the `A`-slice map at
`u=(u_0,u_1,...,u_q)` is the `d x d` matrix

```
M(u) = [[ 0 , u^T ],
        [ u , u_0 I_q ]].
```

Block determinant: `det M(u) = - u_0^{q-1} (sum_{j=1}^q u_j^2)` (Schur
complement for `u_0 != 0`; immediate for `u_0=0`). Ranks: `u_0=0, u!=0` gives
rank 2; `u_0!=0, u=0` gives rank `q`; generic `u_0!=0` gives rank `d`;
isotropic `u_0!=0, sum u_j^2=0` gives rank `q` (over `C`). Hence
`m(U_d)=min(2,q)`: `1` for `d=2`, `2` for `d>=3`. Therefore
`R_(U_d) >= (d-1)+m = d+1` for `d>=3`, and `>=2` for `d=2`.

**Lower bound (Koszul, independent).** First Koszul flattening over `Q`:
`K_1(T): A otimes B^* -> Lambda^2 A otimes C`,
`X otimes beta |-> sum T^{ijk} beta(b_j) (a_i wedge X) otimes c_k`.
Exact RREF over `Q` for `d=2..8` (and algebraic kernel proof for all `d>=3`)
gives `rank K_1(U_d) = d^2 - 1` for `d>=3`, with 1-dimensional kernel
`span{ sum_{i=0}^{d-1} e_i otimes b_i^* }`. Explicit proof: write
`X = sum_{l,j} c_{lj} e_l otimes b_j^*`. The `c_0`-component of `K_1(U_d)(X)`
is `sum_{l,j>=1} c_{lj} (e_j wedge e_l) otimes c_0`; vanishing gives
`c_{0b}=0` (`b>=1`) and `c_{ab}=c_{ba}` (`a,b>=1`). The `c_{j0}`-component
(`j0>=1`) is `sum_l [c_{l j0}(e_0 wedge e_l) + c_{l 0}(e_{j0} wedge e_l)]`,
giving `c_{a j0}=0` for `a != 0,j0`, `c_{j0,j0}=c_{00}`, and `c_{l0}=0` for
`l != 0,j0`. For `q>=2` these force `c_{l0}=c_{0b}=0` and all off-diagonal
entries to vanish, while all diagonal entries equal `c_{00}`: `C=lambda I_d`,
kernel dimension 1. (For `q=1`, `c_{10}` is unforced and kernel dimension 2.)
For `d=2`, `rank K_1=2`. The LO15 inequality
`R_(T) >= rank K_1(T) / binom(d-1,1)` yields
`R_(U_d) >= (d^2-1)/(d-1) = d+1` for all `d>=3` and `>=2` for `d=2`.

**Upper bound (explicit degeneration).** For `d>=3`, BL16 eq. (2) (explicit
`q+2`-term degeneration of the big `T_{CW,q}`) projected along
`e^{[2]} -> 0` gives the identity (in `Q(eps)`, exact symbolic verification
for `q=1..6`, expansion proof for all `q`):

```
E = sum_{j=1}^q eps (e_0 + eps e_j)^{otimes 3}
    - (e_0 + eps^2 sum_{j=1}^q e_j)^{otimes 3}
    + (1 - q eps) e_0^{otimes 3}
  = eps^3 U_{q+1} + O(eps^4).
```

Thus `E/eps^3 = (eps^{-2} sum_j (e_0+eps e_j)^{otimes 3}
- eps^{-3}(e_0+eps^2 sum_j e_j)^{otimes 3}
+ (eps^{-3}-q eps^{-2}) e_0^{otimes 3}) -> U_{q+1}`, a sum of `q + 2` cubes
(rank-one tensors), so `R_(U_{q+1}) <= q+2 = d+1`. For `d=2` the 2-term
identity of §3.1 gives `R_(U_2)=2`.

Therefore `R_(U_d)=2` (`d=2`) and `d+1 = q+2` (`d>=3`). Note the `q=1`
exception: a literal reading of `R_(T_{cw,q})=q+2` at `q=1` would give 3, but
`T_{cw,1}=W` has border rank 2; BL16 §4.1 states `q>=2` and cites BCS97
Exercise 15.14(3) for the exact value.

### 3.4 Exact rank bounds (`CW05`)

CCCGW17 Proposition 4.4: for `b>=2`, `n>=2`, `a+1>=b`,
`F = x_0^a(x_1^b+...+x_n^b)` has Waring rank `(a+1)n` over an algebraically
closed field of characteristic 0. With `a=1, b=2, n=q>=2`:
`rk_Waring(x_0(x_1^2+...+x_q^2)) = 2q`; scaling by 3 preserves Waring rank.
Since symmetric rank >= tensor rank and border rank <= tensor rank,
`q+2 <= rank_C(U_{q+1}) <= 2q` for `q>=2`. For `q=2` both equal 4; for `q>=3`
the gap is open here (`q=3`: `5 <= rank_C(U_4) <= 6`).

### 3.5 Support/quantum functionals (`CW06`)

`cw_q` is free (CVZ Ex 4.21), so for singleton `theta in P([3])`, Strassen's
upper support functional `zeta_theta` and quantum functional `F_theta` agree
(CVZ Thm 4.19). At vertices `theta=(1,0,0)`, etc., the value is the
flattening rank `d`. At uniform `theta=(1/3,1/3,1/3)`, the support maximum is
attained at the uniform distribution on the `3q` support points, whose
marginal is `(1/3, 2/(3q), ..., 2/(3q))`:

```
rho_uniform(U_d) = H(1/3, 2/(3q),...,2/(3q))
                 = (2/3) log_2 q + h(1/3)
                 = (1/3) log_2(27 q^2 / 4),
zeta_uniform(U_d)= 2^{rho} = 3 (q/2)^{2/3} = (27 q^2/4)^{1/3}.
```

For free tensors CVZ17 Theorem 4.19 gives `rho_theta = E_theta` (a
supremum of linear functions of `theta`, hence convex in `theta`), and it is
`S_3`-symmetric, so its minimum over the simplex is at uniform `theta`; its
maximum is at a vertex (flattening rank `d`). Exact comparison with flattening rank: cube both sides,
`27 q^2/4` vs `d^3`, and
`4 d^3 - 27 (d-1)^2 = (d-3)^2 (4d-3) >= 0`, equality iff `d=3` (using
`q=d-1`; verified explicitly `d=2..12`). Therefore `zeta_uniform(U_d) < d`
for every `d != 3`, and `=3=d` at `d=3`. At `d=3`, `rho_theta <= log_2 3`
for every `theta` (each marginal lives on 3 outcomes) and convexity gives
`rho_uniform <= rho_theta`, so `rho_theta = log_2 3` for every `theta`; thus
all singleton support and quantum functionals take the value `3` on `U_3`
(and on `D_3/Y_3`).

### 3.6 Asymptotic rank/subrank and irreversibility (`CW07`)

- `R~(U_2)=2` (flattening lower 2; border-rank upper 2).
- **Corrected scope (asymptotic rank).** The earlier claim `R~(U_d)=d+1` from
  square border ranks was invalid: border rank is submultiplicative
  (`R_(T^{boxtimes 2}) <= R_(T)^2`), and the `n=2` border rank is an upper
  constraint on the submultiplicative border-rank limit, not a lower bound on
  the asymptotic-rank limit `R~(T)=lim_n R(T^{boxtimes n})^{1/n}`.
  - `R~(U_3)` is **open** in `[3, 3.931)`: flattening rank gives lower 3;
    Alman-Li, CCC 2026 Theorem 1.3 proves `R~(cw_2) < 3.931`; exact rank 4
    gives only `R~<=4`. CHL20 Theorem 1.1 proves
    `R_(T_{cw,2}^{boxtimes 2})=16` (border rank of the square), consistent
    with `R~<3.931`, not `R~>=4`. The open question `R~(cw_2)=3` implies
    `omega=2` (CW90 §11 / Alman-Li Theorem 1.2).
  - For `d>=4`, `R~(U_d)` is **open** in `[d, d+1-delta_d)`: flattening
    lower `d`; Alman-Li Theorem 1.3 gives
    `R~(cw_q) < q+2-delta_q = d+1-delta_d`; CGLV22 square border rank
    `(q+2)^2` is not a lower bound on the asymptotic-rank limit.
- `Q~(U_2) = (27/4)^{1/3} = 2^{h(1/3)}` (Strassen91 Thm 6.7, as cited in
  Barriers21 §2.3; CVZ17 Ex 4.8 for the type-tensor formula).
- `Q~(U_3)=3`: `U_3` is `C`-isomorphic to the tight tensor `D_{(1,1,1)}`
  (Section 3.2); CVZ17 Theorem 4.4/Corollary 4.5 give
  `Q~(Phi)=max_{P in P(Phi)} min_i 2^{H(P_i)}` for the 6-permutation tight
  support `Phi`. Each marginal has at most 3 outcomes so the minimum is
  `<= log_2 3`; the uniform distribution on all 6 permutations has every
  marginal uniform on `{0,1,2}`, giving `min_i 2^{H(P_i)}=3`. Hence
  `Q~(U_3)=3` exactly. (Also `Q~(U_3) <=` flattening rank 3.)
- `d>=4`: `Q~(U_d) <= min_theta zeta_theta = zeta_uniform =
  3((d-1)/2)^{2/3}` (whether equality holds is open because tightness of
  `U_d` for `d>=4` is not established); lower bound `Q~(U_d) >= Q(U_d) >= 2`
  from `U_3 <= U_d` by projection.
- Irreversibility `i(t)=log_2 R~(t)/log_2 Q~(t)`:
  `i(U_2)=1/h(1/3)`, `2i=2/h(1/3)`; for `U_3`, `2i(U_3)` is **open** in
  `[2, 2 log_2(3.931)/log_2 3)` (lower from `R~>=3`, upper from Alman-Li and
  `Q~=3`; no exact improvement over the published Barriers21 table `q=2`
  lower bound `2` is established); for `d>=4`,
  `2i(U_d) >= 6 log_2(d)/log_2(27(d-1)^2/4) -> 3` as `d->infinity` using
  `R~>=d`, consistent with Barriers21 Example 2.16 (`i -> 3/2`).

### 3.7 Balanced `d=3` (`CW09`)

`U_3` has one-party Gram `diag(2,2,2)` -> `rho_i = I_3/3`; `D_3=sqrt(2)Y_3`
has the same; all labeled party bipartition spectra are flat
`(1/3,1/3,1/3)`, entropy `log_2 3`, flattening rank 3. Invariants:

| invariant | `U_3` | `D_3 ~ Y_3` |
|---|---|---|
| exact rank `C` | 4 | 3 |
| border rank `C` | 4 | 3 |
| asymptotic rank | open in `[3,3.931)` | 3 |
| single-copy subrank `C` | 2 | 3 |
| asymptotic subrank | 3 | 3 |
| all singleton support/quantum functionals | 3 | 3 |
| one-party spectra / entropy | `(1/3,1/3,1/3)`, `log_2 3` | same |
| Euclidean price | open | `(3/2) log_2 3` |

So known results already imply a **balanced, full-bipartition-spectrum-matched**
separation at `d=3` by exact rank, border rank and single-copy subrank, but
asymptotic rank is open in `[3,3.931)` (open `R~=3` implies `omega=2`) and is
not a certified separator; **not** by any bipartition spectrum, entropy,
flattening rank or any singleton Strassen support/quantum functional. The
Euclidean geometric price at `d=3` remains open: the Round-16 wire
ordinary-sum upper bound is `log_2 2 + (3/2)log_2 3 = (3/2)log_2 3 + 1`,
strictly above `H_E(D_3) = (3/2)log_2 3`.

### 3.8 Single-copy subrank (`CW10`)

- `Q(U_2)=1` (any field): the `A`-slice space has only one rank-one line
  (`§3.1`); a restriction to `<2>` with flattening ranks 2 forces invertible
  local maps, whose image slice space would be spanned by two independent
  rank-one matrices.
- `Q_C(U_3)=2`: lower from the free diagonal
  `D={(0,1,2),(1,2,0)}` of `D_{(1,1,1)}` (`D_1={0,1}`, `D_2={1,2}`,
  `D_3={2,0}`, and `Phi cap (D_1 x D_2 x D_3)=D`), giving monomial
  restriction `<2> <= D ~ U_3`; upper from the `A`-slice space of
  `D_{(1,1,1)}`, namely `span{J_01,J_02,J_12}` (symmetric zero-diagonal
  matrices): `det(xJ_01+yJ_02+zJ_12)=2xyz`, nonzero elements have rank 2 or 3
  and none has rank 1. A restriction to `Y_3=<3>` has flattening rank 3, which
  forces the `B,C` local maps to be injective (rank 3) on the 3-dimensional
  slice space; then the image slice space would be spanned by three rank-one
  matrices, impossible.
- `d>=3`: `2 <= Q(U_d) <= d` (`U_3 <= U_d` by projecting `e_d -> 0`);
  exact general value open. Over `Q`, `Q_Q(U_3) in {1,2}`, while asymptotic
  subrank over `Q` equals `3` by CVZ17 Remark 1.3 (0/1 tensor spectrum is
  field-independent).

## 4. Ordinary-sum bound: exact threshold, tightness, improvability (`CW11`, `CW12`)

### 4.1 Exact threshold for the Round-16 wire comparison

Place the three parties at the vertices of the unit equilateral triangle
(side 1; `W({A,B,C})=3/2`, pair distances 1). `Y_d` and `D_d` (locally
equivalent over `R`) have `H_E(Y_d)=H_E(D_d)=(3/2)log_2 d`. `U_d` is the sum
of three fixed-vector wires `T_1=e_0 otimes Q_{BC}`, `T_2=...`, `T_3=...` of
dimension `q=d-1`, each of Euclidean price `1 * log_2(d-1)`. The source
ordinary-sum bound (`OpenAI-Euclidean` `prices.tex` eq.
`eq:price-ordinary-sum`, reconstructed in Round 16) gives

```
H_E(U_d) <= (3/2) log_2( sum_{i=1}^3 2^{log_2(d-1)/(3/2)} )
          = log_2(d-1) + (3/2) log_2 3
          = (1/2) log_2(27(d-1)^2).
```

Strict separation `H_E(Y_d) > H_E(U_d)` follows whenever
`(3/2)log_2 d > (1/2)log_2(27(d-1)^2)` iff `d^3 > 27(d-1)^2` with
`g(d)=d^3-27(d-1)^2`: `g(25)=73>0` and
`g(d+1)-g(d)=3d^2-51d+28>0` for all integers `d>=17` (positive root
`(51+sqrt(2265))/6 < 17`). Exact integer scan `2<=d<=200` confirms the strict
inequality holds iff `d>=25`. This is the same `d=25` threshold as Round 16
and is conditional on the cited Euclidean Theorem 1.1/5.3 and ordinary-sum
bound; it does **not** determine `H_E(U_d)` exactly, so the actual first `d`
with `H_E(Y_d)>H_E(U_d)` is open and could lie anywhere in `2..25` (no lower
bound is proved here; `d=2,3` are also open).

### 4.2 Tightness structure and known spectral points

For any spectral point `phi` and any tensors `T_i`,
`phi(sum_i T_i) <= sum_i phi(T_i)` because `sum_i T_i <= direct sum_i T_i`
in the restriction preorder. With `h_phi=delta log_2 phi` (`delta=3/2`),
`h_phi(sum_i T_i) <= delta log_2 sum_i 2^{h_phi(T_i)/delta}`. For
`U_d=T_1+T_2+T_3` all three wire prices are equal (`log_2(d-1)` for the
Euclidean point by symmetry), so the log-sum-exp step is automatically tight
and the ordinary-sum bound is tight **iff** `F_S(U_d)=sum_i F_S(T_i)`
(equality in spectral subadditivity). No proof of this equality for the
unknown Euclidean spectral point `F_S` is available.

For known explicit spectral points the inequality is strict:

- `A`-flattening rank: `F_A(U_d)=d` while `F_A(T_1)=1` (only `A=0` row),
  `F_A(T_2)=F_A(T_3)=d-1=q`, so `sum_i F_A(T_i)=1+2q=2d-1 > d`.
  In price terms the bound is `(3/2)log_2(2q+1)` and the actual value is
  `(3/2)log_2(q+1)`.
- uniform support/quantum functional `phi`: the exact wire price is
  `h_phi(T_i)=(3/2)log_2 phi(T_i)=(3/2)*(2/3)log_2 q = log_2 q` (since
  `phi(T_i)=q^{2/3}`), the bound is `log_2 q+(3/2)log_2 3`, and
  `h_phi(U_d)=(3/2)log_2 zeta_uniform = log_2 q+(3/2)log_2 3 - 1`: the
  ordinary-sum bound overshoots by **exactly 1 bit** for every `d>=2`
  (exact symbolic `log_2` coefficients, no floating point).

### 4.3 Shared-label products cannot improve the bound

On the unit equilateral triangle, a product of shared labels on three parties
with pair-label log-dimensions `a,b,c>=0` and triple-label log-dimension
`g>=0` has Euclidean price `H_E=a+b+c+(3/2)g` (wire law for pair labels,
mean-width `3/2` for triple labels) and party-cut log-ranks
`L_A=a+c+g`, `L_B=a+b+g`, `L_C=b+c+g`. Exact identity:
`2 H_E = 2(a+b+c)+3g = L_A+L_B+L_C`, so
`H_E=(1/2)(L_A+L_B+L_C)`. If `U_d <= P` in the restriction preorder then
flattening-rank monotonicity forces `L_A,L_B,L_C >= log_2 d`, hence
`H_E(P) >= (3/2)log_2 d = H_E(Y_d)`. Thus no shared-label-product restriction
can prove a strict separation below `H_E(Y_d)`; only the 3-wire ordinary-sum
decomposition gives a strict bound, and that only for `d>=25` in this
comparison.

### 4.4 Conditional 1-bit improvement

If a valid placement spectral point `F_S` satisfied the ordinary-sum bound
improved by 1 bit, i.e. `H(U_d) <= log_2(d-1)+(3/2)log_2 3 - 1`, then
`H_E(Y_d) > H(U_d)` would be equivalent to
`4d^3 > 27(d-1)^2` iff `(d-3)^2(4d-3)>0`, i.e. separation would hold for
`d=2` and all `d>=4`, with equality only at `d=3`. This is a conditional
algebraic observation only; no such lower bound for the Euclidean `F_S` is
proved, and we do not claim it.

## 5. Source audit and discrepancies (`CW13`)

Full versions/URLs/theorem numbers are recorded in
`data/results.json.literature` and `manifest.json.primary_sources`; accessed
2026-12-23 via `web_search`/`fetch_content`. Key source statements:

- **CW90 / CGLV22 / CHL20 / BL16**: definitions of `T_{cw,q}` (CGLV22 eq. (1)),
  symmetric form (CGLV22 eq. (5)), border rank `q+2` (CGLV22 §1.2; CHL20 p.2;
  BL16 §4.1 cites BCS97 Ex 15.14(3) and assumes `q>=2`), explicit BL16 eq. (2)
  degeneration, CHL20 Theorem 1.1 `R_(T_{cw,2}^{boxtimes 2})=16`, CGLV22
  Theorem 1.2 Kronecker power border ranks, CHL20 p.2 monomial form of
  `T_{cw,2}`.
- **Strassen88/91, CVZ17, Barriers21**: asymptotic spectrum min/max
  (`Q~=min phi`, `R~=max phi`); tight-tensor formula
  `Q~(Phi)=max_P min_i 2^{H(P_i)}` (CVZ17 Thm 4.4, Cor 4.5); free-tensor
  equality of support and quantum functionals (CVZ17 Thm 4.19, Ex 4.21);
  easy-CW uniform support value `(2/3)log_2 q + h(1/3)` (CVZ17 Ex 4.21;
  Barriers21 §4.2, Thm 5.1); W irreversibility with `log_2 Q~(W)=h(1/3)`
  (Barriers21 §2.3 citing Strassen91 Thm 6.7); `i->3/2` limit for small CW
  (Barriers21 Ex 2.16).
- **CCCGW17 Proposition 4.4** (Waring rank `(a+1)n`) and Remark 4.5; gives
  Waring rank `2q` for `x_0(x_1^2+...+x_q^2)`, `q>=2`.
- **LM15 Proposition 7.1 / LandsbergBook Proposition 5.5.1.1** claim
  `R(T_{q,CW})=2q+1` (and `R(T_{q,CW}^{tilde})=2q+3`).
- **Kawabe25** re-proof of CGLV22 Theorem 1.2 and statement of Koszul
  inequality; note its wording `rank(T_{cw,q})=q+2`.

**Discrepancies / refutations:**

1. **LM15 Proposition 7.1 and LandsbergBook Proposition 5.5.1.1 refuted at
   `q=2` (and incompatible for all `q>=2`).** The claim
   `R(T_{q,cw})=2q+1` gives `R(U_3)=R(T_{2,cw})=5`. Our exact `Q(i)`
   decomposition gives `rank_C(U_3) <= 4`, and border rank `4` gives equality
   `4`, contradicting `5`. Independently, CCCGW17 Proposition 4.4 gives
   Waring rank `2q` for every `q>=2`; tensor rank is at most Waring rank, so
   `rank_C(T_{q,cw}) <= 2q < 2q+1`. (The substitution-method proof in LM15
   appears to double-count a variable that is set to zero in the selected
   row/column; we do not reconstruct their error beyond the certificate.)
2. **`q=1` exception in border-rank statements.** `T_{cw,1}=W=U_2` has border
   rank 2 (flattening rank 2 and explicit 2-term degeneration), not
   `q+2=3`; BL16 §4.1 explicitly assumes `q>=2`, and BCS97 Ex 15.14(3) is
   cited for the `q>=2` exact value.
3. **Kawabe25 wording.** "rank(T_{cw,q})=q+2" is the border rank; the exact
   tensor rank is only known here at `q=1,2` (`3`, `4`) and otherwise bounded
   `q+2 <= rank_C <= 2q`. No counterexample to the paper's border-rank
   theorems is claimed.
4. **Barriers21 table improvement.** Barriers21 Theorem 5.1/table `q=2`
   bound `2` remains the verified lower bound: CHL20 Theorem 1.1 gives
   border rank `16` of the Kronecker square, not `R~(U_3)=4`. With
   `R~(U_3) in [3,3.931)` (Alman-Li Thm 1.3) and `Q~(U_3)=3`, one obtains
   only the open interval `2i(U_3) in [2, 2 log_2(3.931)/log_2 3)`; no exact
   improvement over the published lower bound is claimed.
5. **CVZ17 normalization.** CVZ17 Example 4.21 normalizes by
   `1/sqrt(3q)`; spectral points are scale-invariant for nonzero scalars, so
   all reported dimensionless values and the irreversibility agree with
   unnormalized `U_d`.
6. **AFG14 / CW identity**: the explicit identity of AFG14 §2.2 is for the
   six-constituent big tensor `T_{CW,q}`; after projection to `e^{[2]}` it
   yields the small-tensor degeneration used here (BL16 eq. (2)).

## 6. Honest limitations, non-claims, and preserved negative findings

- No new asymptotic matrix multiplication exponent improvement is claimed;
  all rank/exponent bounds are citations of published results or exact small
  case computations. No statement about `omega` beyond the source conflicts
  is made.
- The Euclidean price separation at `d>=25` is **conditional** on the Round-16
  cited Euclidean Theorem 1.1/5.3 and ordinary-sum bound; the actual threshold
  is open (`H_E(U_d)` is not computed, only bounded above).
- Exact rank `C` for `U_{q+1}` is open for `q>=3`; exact `Q~(U_d)` is open
  for `d>=4`; over `Q`/`R` even `U_3` rank is only bounded `[4,6]` because the
  rank-4 certificate uses `i`.
- `Q~(U_3)=3` relies on external published theorems (Strassen 1991 / CVZ
  Cor 4.5) plus the tight isomorphism `U_3 ~ D_{(1,1,1)}`. `R~(U_3)` is open
  in `[3,3.931)`; CHL20 Theorem 1.1 gives border rank of the Kronecker square
  (16), not asymptotic rank; no exact irreversibility/barrier improvement over
  the published lower bound 2 is claimed.
- `U_d` tightness for `d>=4` is not established; `cw_q` is free (CVZ Ex 4.21)
  but tight only at `q=1` (W) and `q=2` (via `D_{(1,1,1)}`), so
  `Q~ = min_theta zeta_theta` is not claimed for `d>=4`.
- The uniform support/quantum functional value and the 1-bit ordinary-sum gap
  are exact for that functional; they do not prove the Euclidean spectral
  point `F_S` behaves the same way.
- Leg-level (non-party) bipartition spectra of `U_d` vs `D_d` are not
  compared; the equality is for the round-17 party bipartition profile `B(T)`.
- The LN/LM rank refutation is a negative source-audit finding; the published
  book/preprint statements are preserved as citations, not used as premises.

## 7. Open questions

1. Exact complex tensor rank of `U_{q+1}=T_{cw,q}` for `q>=3`:
   `q+2 <= rank_C <= 2q`; at `q=3`, `5` or `6`.
2. Exact asymptotic subrank `Q~(U_d)` for `d>=4`
   (`2 <= Q~ <= 3((d-1)/2)^{2/3}`) and whether `U_d` is tight in some basis.
3. Actual first `d` with `H_E(Y_d)>H_E(U_d)` on the unit equilateral triangle
   (wire bound proves only `d>=25`; `d=2,3` open; no lower bound on actual
   threshold).
4. Whether the Euclidean spectral point `F_S` has strict subadditivity on the
   3-wire decomposition of `U_d` (known explicit spectral points all strict;
   uniform gap exactly 1 bit).
5. Balanced isospectral pairs with differing geometric price for `d>=4`; at
   `d=3` `U_3` vs `D_3` is balanced and spectra-matched with differing rank
   invariants but price open.
6. Exact `rank_Q`, `rank_R` of `U_3` in `[4,6]` (is a rational/real rank-4 or
   rank-5 decomposition possible? Q(i) rank-4 uses `i`).
7. Border rank of `T_{cw,q}^{boxtimes k}` for `k>=2` and `q=2` or `k>=4`
   (partial results in CGLV22/CHL20/Kawabe25; cube conjecture).

## 8. Reproduction

From the repository root:

```bash
python3 -m experiments.round17_cw.run_all
python3 -m pytest -q tests/test_round17_cw.py
```

`run_all.py` writes `experiments/round17_cw/data/results.json` and
`experiments/round17_cw/manifest.json` with SHA-256 hashes of all owned source
files (`__init__.py`, `core.py`, `run_all.py`, `notes.md`, `claims.tsv`,
`tests/test_round17_cw.py`); all checks are deterministic exact arithmetic
(`check_count` recorded in the manifest; zero failures).
