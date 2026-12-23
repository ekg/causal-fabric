# Round-17 lane `fourparty` — connected balanced four-party matched-B rank separation

Owner `round17-fourparty` · prefix `R17FOUR-` · round 17.

## Result

Let
```
T1 = M_2(A1,B,C) ⊗ Bell(A2,D),   T2 = Delta_4(A1,B,C) ⊗ Bell(A2,D)
```
where `M_2 = Σ_{i,j,k∈{0,1}} |i,j>_{A1}|j,k>_B|k,i>_C` is the 3-party
`2×2` matrix-multiplication tensor (same as `3EPR` / balanced-lane `M_2` after
basis relabeling), `Delta_4 = Σ_{i=0}^3 |i>_{A1}|i>_B|i>_C`, and
`Bell = |0>_{A2}|0>_D + |1>_{A2}|1>_D`. Group `A1` and `A2` into one party
`A = A1⊗A2` of local dimension `8`. Then `T1,T2 ∈ C^8⊗C^4⊗C^4⊗C^2`.

**Theorem (proved, exact).**
1. `B(T1)=B(T2)` on all 7 unordered labeled bipartitions (14 ordered cuts):
   every cut is flat, with nonzero ranks `[8,4,8,4,8,4,2]` for masks
   `[A,B,AB,C,AC,BC,ABC]` and `D` rank `2`; normalized nonzero eigenvalues are
   `1/r` with multiplicity `r`, zeros `dim_S-r`. In particular all four
   singleton cuts are flat:
   `ρ_A=I_8/8`, `ρ_B=I_4/4`, `ρ_C=I_4/4`, `ρ_D=I_2/2`, so both tensors are
   balanced and have identical completely mixed one-party marginals.
2. Both tensors are **connected** at the party level: every nontrivial
   bipartition flattening rank is `>1` (minimum rank `2`), so neither is a
   product across any party cut.
3. **Exact tensor rank separation:** `R(T2)=8` (eight-term support and
   `A|BCD` flattening rank 8), while `R(T1)>=9`; explicit Strassen7⊗Bell2 gives `R(T1)<=14`, while support gives `<=16`.
   Therefore `T1,T2` are not locally `GL`-equivalent and not locally
   unitary-equivalent. Both tensors are concise (`rank_i = dim_i` for every
   singleton cut); any local-map restriction between concise tensors of the
   same local dimensions must have every local map full-rank hence invertible,
   i.e. is a `GL` equivalence. Hence `T1` and `T2` are **restriction-incomparable**:
   `T1≰T2` and `T2≰T1`.
4. The construction is an honest controlled lift: splitting `A=A1⊗A2`
   exposes `M_2/Delta_4` and the Bell edge, and the pair shares party `A`, so
   it is not an independent party-partition product; nevertheless it is a
   genuinely connected four-party tensor network with matched complete
   labeled B and exact rank separation. No geometric-price separation is
   claimed.

## General connected n-party family (all n>=4)

For every `m>=1`, let `n=m+3` and define
```
T1_m = M2(A1,B,C) ⊗ Bell(A2,D1) ⊗ ... ⊗ Bell(A_{m+1},D_m),
T2_m = Delta4(A1,B,C) ⊗ Bell(A2,D1) ⊗ ... ⊗ Bell(A_{m+1},D_m),
```
grouping `A=A1⊗A2⊗...⊗A_{m+1}` (dim `4·2^m`), `dim B=dim C=4`,
`dim D_r=2`. The same cut-rank factorization proves all cuts are flat and
matched: for a cut `S` the rank is `r0(S)·2^{#{r: A,D_r separated}}`, where
`r0=1` if `A,B,C` are all on one side and `4` otherwise; all cuts have rank
>1 (connected), all singleton cuts flat (balanced), and both tensors are
concise. Exact ranks: `R(T2_m)=4·2^m` (two upper = support `4·2^m` and
`A|rest` flattening rank `4·2^m`); for `T1_m`, the `A|rest` row space has
`4·2^m` rows and for each `q∈{0,1}^m` its `B-C` block is `diag(C_q,C_q)`
(rank 0/2/4), so no rank-one element lies in the row space and
`R(T1_m)>=4·2^m+1` (upper `7·2^m` via Strassen7⊗Bell2^m; support gives `8·2^m`). Thus for every `n>=4` the
pair is a connected balanced concise restriction-incomparable matched-B
family with exact rank gap `4·2^{n-3}=2^{n-1}` vs `>=2^{n-1}+1`. This is an
infinite connected-party family, not merely a single `n=4` example. It
remains a controlled lift (splitting `A` exposes the seed and Bell edges) and
does not yield a geometric-price separation.

## Proof of B equality and flatness

Use the explicit supports:
```
T1 = Σ_{i,j,k,q∈{0,1}} |(i,j,q)>_A |(j,k)>_B |(k,i)>_C |q>_D
   = Σ_{i,j,k,q} |i,j,q ; j,k ; k,i ; q>
T2 = Σ_{i=0}^3 Σ_{q∈{0,1}} |(i,q)>_A |i>_B |i>_C |q>_D.
```
Both have `||T1||²=16`, `||T2||²=8`. For each cut we computed the exact cut
Gram matrix `G_S=M_S M_S^T` with `Fraction` arithmetic (dimensions ≤32) and
verified `G_S²=(tr G_S/rank)G_S` and `tr G_S=||T||²`. Hence the normalized
nonzero spectra are exactly flat `1/rank` with multiplicity `rank`, and zeros
`dim_S-rank`. The ranks match across all 7 unordered cuts; details are in
`data/results.json` (`profiles.T1/T2.cuts`). Examples:
- `A|BCD`: both rank 8 flat `1/8` (T1 rows have two entries each;
  `T2` has 8 diagonal rows).
- `B|ACD`, `C|ABD`, `D|ABC`: both rank `4,4,2` flat `1/4,1/4,1/2`.
- `AB|CD` and `AC|BD`: both rank 8 flat `1/8`; `BC|AD`: both rank 4 flat
  `1/4`.

Connectivity follows immediately from all cut ranks >1.

## Laminar quantum-functional blindness

Both `T1_m` and `T2_m` lie in the laminar-quantum-robust sub-semiring
`T_lq` of Botero et al.: `T1_m` is a graph tensor (triangle with `m` pendant
Bell edges; Botero et al. inclusion of graph tensors in `T_lq`), while
`T2_m` is the Kronecker product in the `n`-party semiring of embeddings of
the unit tensors `U_4^3` (`Delta_4`) and `U_2^2` (`Bell`), and `T_lq` is a
sub-semiring containing all embedded unit tensors (Botero et al. Def. 4.1,
Prop. 4.2, Thm. 4.6 and graph-tensor inclusion). For every laminar weighting
`theta`, the upper quantum functional satisfies
`E^theta(T) <= M^theta(T) = sum_b theta_b log_2 R_b(T)` and the lower
functional `E_theta(T) >= H_theta(T)`; when every cut of `T` is flat (maximal
entropy for every cut rank), `H_theta(T)=M^theta(T)`, so equality holds and
`F_theta(T)=F^theta(T)=prod_b R_b(T)^{theta_b}`. Since all cut ranks of
`T1_m` and `T2_m` match, every laminar quantum functional on `T_lq`, and
every universal extension obtained from it, is blind on the family. This does
not exclude exotic points outside `T_lq`; no such separator is constructed.

## Exact ranks

**T2:** eight support terms give `R(T2)<=8`. The `A|BCD` flattening is a
`8×32` matrix with one `1` in each of 8 distinct rows and distinct columns,
so rank 8; tensor rank is at least any flattening rank. Hence `R(T2)=8`.

**T1:** the `A|BCD` flattening has 8 rows (indexed `a=(i,j,q)`) and rank 8;
each row has two `1`s at columns `(B=(j,k),C=(k,i),D=q)`, `k=0,1`, with row
supports disjoint. Suppose `R(T1)=8`. Any rank-8 decomposition
`T1=Σ_{l=1}^8 a_l⊗m_l` with `m_l=b_l⊗c_l⊗d_l` induces a rank-8 factorization
of the `A|BCD` flattening with the eight `m_l` linearly independent; hence
`m_l` lie in the row space `R` of the flattening. We show `R` contains no
nonzero rank-one tensor.

A general element of `R` is determined by coefficients `c_{i,j,q}` for the
eight rows. For each fixed `D` value `q`, its `B×C` matrix (rows indexed
`B=(j,k)`, columns `C=(k',i)`) has entries
```
M_q[(j,k),(k',i)] = c_{i,j,q} if k=k', else 0,
```
i.e. in the ordering `(j,k)` and `(k',i)` it is `diag(C_q,C_q)` where
`(C_q)_{j,i}=c_{i,j,q}` (up to transpose). A nonzero `diag(C_q,C_q)` has rank
`2 rank(C_q) ≥ 2`, never `1`. If a nonzero element `m=b⊗c⊗d ∈ R` existed and
`d_q≠0`, then its `q`-block would be a scalar multiple of `b⊗c`, a rank-≤1
`B×C` matrix; by the block form it must be zero, forcing `C_q=0` (and the
whole `q` block zero). If `d` has one nonzero component, `m=0`; if it has two,
both blocks must vanish, so `m=0`. Contradiction. Therefore no rank-one element
lies in `R`, so no rank-8 decomposition exists: `R(T1)≥9`; `R(T1)≤14` via the explicit Strassen7⊗Bell2 decomposition
(and `≤16` from the 16-term support). In particular `R(T1)>R(T2)` and the pair is not `GL`- or
`LU`-equivalent.

Exact certificates in `data/results.json` verify the block structure on all
eight basis rows, flatness/equality of all cuts, exact ranks and connectivity.

## Scope and relation to earlier lanes

- This is **unconditional Level-I connected four-party structural
  separation**: identical complete labeled bipartition spectra, identical
  maximally mixed one-party marginals, no local-invertible equivalence, and
  exact tensor-rank separation `8` vs `>=9`.
- It **does not** provide a geometric-price separation, does not construct a
  new universal spectral point, and does not eliminate the local-filtering
  loophole for geometric prices: geometric-price separation for balanced
  pairs remains open (see `round17_realize`: GP1–GP7 separator for
  `Delta_4/M_2` is equivalent to the open `omega>2`, and `Y_3/U_3` is
  conditional on `omega>2`).
- Honest construction caveat: `T1,T2` are obtained from the 3-party seed
  `M_2`/`Delta_4` by attaching a Bell edge on an ancilla subsystem `A2` of
  party `A` and fresh party `D`. They are connected at the level of the four
  parties (all party-cut flattening ranks >1), but splitting `A=A1⊗A2`
  reveals the seed and Bell factor. Thus this is a controlled lifted
  separation, not an irreducible four-party phenomenon under subsystem
  splitting. It is still a valid connected four-party matched-B rank
  separation with no independent party-partition product factorization.
- Sources/prior: standard `Bell` pair and `M_2` `2×2` matrix-multiplication
  tensor (Strassen/Winograd rank 7 is classical context; the rank lower bound
  for `T1` is proved here self-containedly without using `R(M_2)=7`, only the
  support/flattening and row-space obstruction). `Delta_4/M_2` balanced
  matched-B rank separation in Round-17 balanced lane; D4/Q8 LU-collapse and
  OA/AME obstructions in Round-17 regular/isospectral lanes.

## Post-audit reconciliation (fourparty audit `R17FOURAUD-`)

The independent audit replicated all 5 original mathematical claims and recorded
D1–D4. Fixed in this lane: caps `matrix_max_dim` corrected 32→128; cut-mask wording
clarified 7 unordered + complements 8..14 (mask15 excluded; D singleton is complement
of ABC|D, no double count); both-side zero multiplicities (`zero_multiplicity_S`,
`zero_multiplicity_comp`) now stored and compared; rank upper bound tightened from
16 to 14 (Strassen 7-term M2 × 2 Bell), and for general m to `7·2^m`. Exact rank of
T1 remains open in `[9,14]` (general `[4·2^m+1,7·2^m]`). The audit also independently
identified T1 as the exact weighted graph tensor on triangle+Bell edges and verified
the laminar `T_lq` flat-cut blindness later added as claim 07; audit target snapshot
covered claims 01–05, while claims 06–07 are direct all-m/`T_lq` extensions checked
by lane tests and are noted for any future audit refresh.
