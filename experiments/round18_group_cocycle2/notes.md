# Round-18 Wave-8 lane `round18_group_cocycle2` — extended group/cocycle catalogue, exact partial-transpose rank formula and twisted Frobenius determinant identity

Owner: `round18-group-cocycle2` · round 18 · active goal `my0rmxio-n1hkoc` ·
claim prefix `R18GC2-` · lane directory `experiments/round18_group_cocycle2/` ·
test file `tests/test_round18_group_cocycle2.py` · base commit `47a5794`.

Commands:

```bash
python3 -m experiments.round18_group_cocycle2.run_all
python3 -m pytest -q tests/test_round18_group_cocycle2.py
```

All central arithmetic is exact: Python `int` and `fractions.Fraction`,
cyclotomic fields `Q(zeta_n)` for `n in {1,3,4,6,8,12}` represented as
polynomials modulo `Phi_n`, exact integer/rational/cyclotomic ranks (cyclotomic
ranks by `Q`-realification followed by gcd-reduced fraction-free elimination),
and exact `GF(2)` bit-mask linear algebra.  There is **no floating point, no
randomness, no wall clock, no third-party numerical library and no sibling-lane
import** in `__init__.py`, `core.py`, `sections.py`, `run_all.py`,
`data/results.json` or `manifest.json`.  Committed sibling lanes and root
documents are read only as committed text for context; they are never imported
or edited.  Bounded finite computations carry declared caps and certify finite
facts only; no finite computation is promoted to an unbounded or asymptotic
theorem.

**Startup primary-literature verification (executed before any lane file was
written).**  `web_search` response ids: `my0zg6bjsp2jnt` (partial-transpose
rank / twisted group algebra), `my0zggtta0454m` (Schur multipliers of small
groups D4/Q8/A4), `my0zgj2ru0i26c` (Frobenius group determinant / twisted group
algebras), `my0zgj3oj58x4f` (orthogonality of projective representations),
`my0zh2c2g4jr4c` and `my0zh8re2u70gx` (partial-transpose rank searches).
`fetch_content` response ids: `my0zglw5gp1cqu` (Yamaguchi abstract),
`my0zgm0okff24s` (CVZ abstract), `my0zglrq5q4r6d` (Waldron abstract),
`my0zgob9qm86if` (Waldron arXiv:1806.06067v1 full HTML), `my0zgp21leuli5`
(Yamaguchi arXiv:1405.1900v1 full HTML), `my0zgtfqoxkot6` (CVZ
arXiv:1709.07851v3 full HTML).  Exact versions, URLs, theorem labels and
declared ASCII snippet SHA-256 hashes are in `data/results.json`
(`primary_sources`).  Carried metadata (not re-fetched) are flagged in §11.

Status labels: **proved** (exact symbolic argument and/or exact certificate in
this lane), **independently reproduced** (recomputed exact certificate agreeing
with a committed sibling value or a named external result), **conditional**
(explicit external or open premiss), **open**, **refuted**.

---

## 0. Short verdict

1. **Extended exact catalogue (14 records, orders 6, 8, 12, 16).**  We extend
   the 4-party `T_{G,alpha}` and 3-party `A_{G,alpha}` catalogue beyond
   order-4 and trivial-cocycle `D4`/`Q8` to: order 6 `C6_triv`, `S3_triv`;
   order 8 `Z2Z4_triv`, `Z2Z4_nontriv`, `D4_triv`, `D4_nontriv`, `Q8_triv`;
   order 12 `A4_triv`, `A4_nontriv`, `Z2Z6_triv`, `Z2Z6_nontriv`; order 16
   `Z4Z4_triv`, `Z4Z4_wm1`, `Z4Z4_wi`.  Nontrivial cocycles include genuine
   **nonabelian** Schur classes on `D4` and `A4` (projective irreps from the
   double covers `D_16` and `SL(2,3)`/`2T`) and a **complex order-4** cocycle
   `alpha((a1,a2),(b1,b2)) = i^{a2 b1}` on `Z4^2` (field `Q(i)`).  Group
   associativity, inverses, normalised unit-modulus cocycle identity over all
   `d^3` triples and support `d^2` distinct unit-modulus keys are verified with
   0 violations (check `C02`).
2. **All-cut flat profiles and balance/concise/connected.**  Every record
   satisfies the universal flat profile on all 14 (4-party) and 6 (3-party)
   labelled cuts: `[d,d,d^2,d,d^2,d,d]` for `T_{G,alpha}` and `[d,d,d]` for
   `A_{G,alpha}`, with exact Gram block ranks, `K^2=(tr/rank)K` flatness and
   global eigenvalue `norm_sq/rank` checks, balanced, concise, connected and
   complement-spectrum reciprocity (check `C03`).  This independently
   reproduces committed `R18ALSEP` on the enlarged catalogue.
3. **Wedderburn block classification (exact).**  Exact centre dimensions and
   the unique degree multiset from `(d, centre dim)` plus explicit projective
   irreps with distinct characters spanning the full `d`-dimensional dual give:
   `C6_triv` `[1^6]`; `S3_triv` `[1,1,2]`; `Z2Z4_triv` `[1^8]`;
   `Z2Z4_nontriv` `[2,2]`; `D4_triv`/`Q8_triv` `[1^4,2]`; `D4_nontriv` `[2,2]`;
   `A4_triv` `[1,1,1,3]`; `A4_nontriv` `[2,2,2]`; `Z2Z6_triv` `[1^12]`;
   `Z2Z6_nontriv` `[2,2,2]`; `Z4Z4_triv` `[1^16]`; `Z4Z4_wm1` `[2^4]`;
   `Z4Z4_wi` `[4]` (`M_4(C)`) (check `C04`).
4. **New exact invariant formula: partial-transpose rank (Theorem PT).**
   For every finite group `G` of order `d` and every normalised unit-modulus
   2-cocycle `alpha`, with `C^alpha[G] ~= direct_sum_i M_{d_i}(C)`,
   ```
   rank( rho_{01}^{T_1} ) = sum_i d_i^4 ,
   ```
   where `rho_{01} = Tr_{23}|T_{G,alpha}><T_{G,alpha}|` and `T_1` is the
   partial transpose on party 1.  This extends the committed abelian formula
   `|G|^2/|R|` (which equals `|R|(d/|R|)^2 = sum_i d_i^4` for abelian `G`) to
   all finite groups and cocycles.  Direct exact ranks verify the formula on
   all 14 records: `6, 18, 8, 32, 20, 32, 20, 84, 48, 12, 48, 16, 64, 256`
   (check `C05`).
5. **PT separation (17 pairs, non-LU).**  Among same-order matched-profile
   records, 17 pairs have different exact PT ranks (order 6: 1, order 8: 8,
   order 12: 5, order 16: 3).  Because PT rank is a local-unitary invariant,
   each pair is non-LU.  PT rank is **not** a GL invariant/monotone (committed
   `R18AR-03` filter certificate `4 -> 16`), so PT alone is not used for
   non-GL (check `C10`).
6. **New exact invariant formula: twisted Frobenius determinant identity
   (Theorem TD).**  For every finite group `G` and normalised unit-modulus
   2-cocycle `alpha`, with slice matrix `M_lambda[a,b] = lambda_{ab} alpha(a,b)`
   and `D_T(lambda) = det(M_lambda)`,
   ```
   D_T(lambda) = eps * (prod_{b in G} alpha(b,b^{-1})) *
                 prod_{rho in Irr(C^{alpha^{-1}}[G])} det(rho(z_lambda))^{deg rho},
   ```
   where `eps` is the sign of the inversion permutation `b -> b^{-1}` and
   `z_lambda = sum_g lambda_g u_g` in `C^{alpha^{-1}}[G]`.  Verified exactly on
   4 deterministic rational probes per record for all 14 records (every record
   has at least one nonzero determinant probe) (check `C06`).  For trivial
   `alpha` this reduces to the classical Frobenius group determinant
   (Yamaguchi Theorem 1/8).
7. **Determinant factor pattern ledger.**  `D_T` is squarefree iff
   `C^alpha[G]` is commutative (`G` abelian and `alpha` cohomologically
   trivial); guaranteed power exponent is `gcd_i d_i`; maximal
   irreducible-factor multiplicity lower bound is `max_i d_i`.  For every
   `M_2` block the `2x2` block determinant polynomial is an irreducible
   quadratic (exact symmetric coefficient matrix rank 4), and distinct `M_2`
   blocks are pairwise non-proportional quadratic forms (check `C06`).
8. **Exact `GF(2)` cocycle cohomology census (new groups incl. nonabelian).**
   Exact bit-mask RREF gives `dim Z^2`, `dim B^2`, `dim H^2(G;F_2)`,
   `dim Hom(G,F_2)` and the 2-torsion image dimension for the 8 groups
   `C6, S3, Z2xZ4, D4, Q8, A4, Z2xZ6, Z4xZ4`: `+1/-1` cocycle class counts
   `1,1,2,2,1,2,2,2`; for abelian groups these are the 2-torsion subgroups of
   `H^2(G;C*)` (`Z2xZ4` 2, `Z2xZ6` 2, `Z4xZ4` 2-torsion size 2 inside order-4
   `H^2`); for nonabelian groups they match standard Schur multiplier orders
   `S3=1, D4=2, Q8=1, A4=2`.  Nontriviality of the six nontrivial records is
   certified exactly (non-membership in the `GF(2)` coboundary subspace, or
   nondegenerate alternating bicharacter for `Z4Z4_wi`) (check `C07`).
9. **Single-copy rank ledger and unconditional rank separations.**  With
   `R(M_2)=7` exact (Strassen 1969 + Winograd 1971) and Alder–Strassen
   `R(A)>=2 dim A - t(A)`, single-copy ranks are exact for every record whose
   blocks have sizes `1` or `2` (e.g. `S3 9`, `C^4+M_2 11`, `M_2^2 14`,
   `M_2^4 28`, `M_2^3 21`), with intervals `A4_triv [20,30]` (`C^3+M_3`) and
   `Z4Z4_wi [31,49]` (`M_4`).  15 same-order pairs have disjoint rank windows
   (check `C08`).
10. **Asymptotic spectral ledger (conditional on `omega`).**
    `Q~(A_{G,alpha}) = |G|` exactly for all records; `R~(A_{G,alpha}) =
    sum_i d_i^omega` with exact forms (listed in §9).  Every form evaluates to
    `|G|` at `omega=2` and is strictly greater than `|G|` under `omega>2`
    whenever some block has size `>=2`; 17 same-order pairs have distinct
    `R~` forms, strictly ordered under `omega>2` (open).  `<|G>|_3 <~
    A_{G,alpha}` holds unconditionally.  For `T_{G,alpha}`,
    `R~(T) = |G|^2` exactly (no rank/asymptotic-rank separation); `Q~(T)` is
    open (check `C09`).
11. **Single-copy restriction structure (17 pairs).**  The determinant factor
    pattern is a `GL^4` invariant; all records are concise with full singleton
    flattening rank `d`, so full-rank singleton rigidity forces any
    single-copy restriction between same-format concise records to be `GL`
    equivalence.  It follows that the 17 same-order pairs with different
    determinant patterns are non-`GL` and single-copy
    restriction-incomparable in both directions (check `C10`).  We explicitly
    do **not** use the refuted balanced 1-uniform rigidity lemma (sibling
    `R18AR-04`).
12. **Honest negatives / unseparated pairs.**  `D4_triv` vs `Q8_triv` (same
    blocks `[1^4,2]`, PT rank 20), `Z2Z4_nontriv` vs `D4_nontriv` (both `[2,2]`,
    PT 32) and `A4_nontriv` vs `Z2Z6_nontriv` (both `[2,2,2]`, PT 48) are not
    separated by PT rank, determinant pattern or single-copy rank; they are
    not claimed equivalent.  `A4_triv` rank window `[20,30]` overlaps the exact
    rank `21` of `A4_nontriv`/`Z2Z6_nontriv`.  No unconditional distinct
    asymptotic restriction class is claimed.

---

## 1. Definitions, fields, hypotheses, caps

Machine-readable in `data/results.json["definitions"]` and
`parameters.caps` (`sections.CAPS`).

- Parties `[n] = {0,...,n-1}`; labelled cut `A | A^c` for nonempty proper
  `A`.  Canonical masks contain party 0: 14 masks for arity 4, 6 for arity 3.
- `T_{G,alpha} = sum_{a,b in G} alpha(a,b) |a,b,ab,(ab)^{-1}>` (4-party,
  support `d^2`); `A_{G,alpha} = sum_{a,b in G} alpha(a,b) |a,b,ab>` (3-party
  algebra multiplication tensor of `C^alpha[G]`, support `d^2`).
- `alpha: G x G -> U(1)` normalised 2-cocycle:
  `alpha(1,g)=alpha(g,1)=1`, `alpha(a,b)alpha(ab,c)=alpha(b,c)alpha(a,bc)`.
- `C^alpha[G]`: basis `u_g`, `u_g u_h = alpha(g,h) u_{gh}`; semisimple over
  `C`, so `C^alpha[G] ~= direct_sum_i M_{d_i}(C)` with `sum d_i^2 = |G|`.
- Balanced (1-uniform): every singleton reduced state is `I_d/d`; certified by
  flat singleton cuts of rank `d`.  Concise: singleton flattening ranks equal
  the local dimension.  Connected: every proper nontrivial cut rank `> 1`.
- Flat: cut Gram has a single nonzero eigenvalue `tr/rank` (normalised
  `1/rank`); certified blockwise by `K^2 = (tr/rank) K` and globally by
  `block_eigenvalue = norm_sq/total_rank` on every block.
- PT: `P = rho_{01}^{T_1}` with `rho_{01} = Tr_{23}|T><T|`; rank is a
  local-unitary invariant.
- `D_T(lambda) = det(sum_c lambda_c M_c)`, `M_c[a,b] = alpha(a,b)` if `ab=c`
  else 0 (slice determinant for partition `{0,1}|{2,3}`; `GL^4` invariant).
- Single-copy rank: `R(A_{G,alpha})` = rank of the algebra multiplication
  tensor = bilinear complexity of `C^alpha[G]`.
- **Fields**: `Q` (records with rational output), `Q(i)` (`Z4Z4_wi`,
  `Q8_triv` std rep), `Q(zeta_3)` (`A4_triv` characters), `Q(zeta_6)`
  (order-6 cyclic characters), `Q(zeta_8)` (`D4_nontriv` spin reps),
  `Q(zeta_12)` (`A4_nontriv` spin reps + order-3 twists); asymptotic
  statements over `C` via cited theorems.
- **Caps** (`sections.CAPS`, `results.json.parameters.caps`): 14 records;
  group orders `<=16`; max support 256; 14/6 labelled cuts; Gram block size
  `<=16`; PT matrix dimension `<=256` (realified integer matrix `<=512`);
  determinant matrix size `<=16`; 4 deterministic probes per record;
  quadratic form matrices `<=16`; GF(2) matrices `<=4096` rows and `<=225`
  variables; centre linear system `<=256` rows.  Bounded certificates certify
  finite facts only.

---

## 2. Extended group/cocycle catalogue (14 records)

Exact records (`core.make_records`):

| key | group | d | field | cocycle | Wedderburn blocks | centre dim | PT rank |
|---|---|---|---|---|---|---|---|
| `C6_triv` | `C_6` | 6 | `Q(zeta_6)` | trivial | `[1^6]` | 6 | 6 |
| `S3_triv` | `S_3` | 6 | `Q` | trivial | `[1,1,2]` | 3 | 18 |
| `Z2Z4_triv` | `Z_2 x Z_4` | 8 | `Q(zeta_4)` | trivial | `[1^8]` | 8 | 8 |
| `Z2Z4_nontriv` | `Z_2 x Z_4` | 8 | `Q(zeta_4)` | `(-1)^{a2 b1}` | `[2,2]` | 2 | 32 |
| `D4_triv` | `D_4` | 8 | `Q` | trivial | `[1^4,2]` | 5 | 20 |
| `D4_nontriv` | `D_4` | 8 | `Q(zeta_8)` | nontriv Schur class | `[2,2]` | 2 | 32 |
| `Q8_triv` | `Q_8` | 8 | `Q(zeta_4)` | trivial | `[1^4,2]` | 5 | 20 |
| `A4_triv` | `A_4` | 12 | `Q(zeta_3)` | trivial | `[1,1,1,3]` | 4 | 84 |
| `A4_nontriv` | `A_4` | 12 | `Q(zeta_12)` | nontriv Schur class | `[2,2,2]` | 3 | 48 |
| `Z2Z6_triv` | `Z_2 x Z_6` | 12 | `Q(zeta_6)` | trivial | `[1^12]` | 12 | 12 |
| `Z2Z6_nontriv` | `Z_2 x Z_6` | 12 | `Q(zeta_6)` | `(-1)^{a2 b1}` | `[2,2,2]` | 3 | 48 |
| `Z4Z4_triv` | `Z_4^2` | 16 | `Q(zeta_4)` | trivial | `[1^16]` | 16 | 16 |
| `Z4Z4_wm1` | `Z_4^2` | 16 | `Q(zeta_4)` | `(-1)^{a2 b1}` | `[2^4]` | 4 | 64 |
| `Z4Z4_wi` | `Z_4^2` | 16 | `Q(zeta_4)` | `i^{a2 b1}` | `[4]` (`M_4`) | 1 | 256 |

- `D_4 = <r,s | r^4=s^2=1, srs=r^{-1}>`; `D4_nontriv` is derived from the
  projective representation `r -> diag(zeta_8, zeta_8^{-1})`, `s -> [[0,1],[1,0]]`
  of the double cover, giving a normalised `+-1` cocycle (two inequivalent
  2-dim projective irreps `k=1,3`).
- `A4_nontriv` is derived from the binary tetrahedral group
  `2T = SL(2,3)` (24 unit quaternions as `2x2` matrices over `Q(i)`), quotient
  by `+-1`, with a deterministic isomorphism `2T/{+-1} -> A_4` and section
  representative `+1` on the identity coset, giving a normalised `+-1` cocycle
  and three inequivalent 2-dim projective irreps (twists by the three 1-dim
  characters of `A_4`).
- `Z2Z4_nontriv`, `Z2Z6_nontriv`, `Z4Z4_wm1`, `Z4Z4_wi` use
  bimultiplicative cocycles `alpha((a1,a2),(b1,b2)) = w^{a2 b1}` with
  `w = -1` or `w = i`; for `Z4Z4_wi`, `M_4(C)` is realised by the exact
  `4x4` clock/shift projective representation over `Q(i)`.

For every record exact checks record: group associativity/inverses (`d^3`
triples), cocycle normalisation, unit modulus and cocycle identity over all
`d^3` triples (0 violations), support `d^2` with distinct keys and
unit-modulus coefficients (`C02`).

---

## 3. Universal flat profiles on all labelled cuts

Exact `cut_gram_report` builds the support-fibre graph on the smaller
flattening side, decomposes the Gram matrix into connected components, computes
each block rank over `Q(zeta_n)` and checks exact `K^2=(tr/rank)K` plus global
`block eigenvalue = norm_sq/total_rank`.  For all 14 records:

- 4-party `T`: all 14 labelled cuts flat; canonical masks
  `[1,3,5,7,9,11,13]` have ranks `[d,d,d^2,d,d^2,d,d]`; singleton cuts rank
  `d`; balanced, concise, connected; complement cuts have equal ranks.
- 3-party `A`: all 6 labelled cuts flat; canonical masks `[1,3,5]` have ranks
  `[d,d,d]`; balanced, concise, connected.

This is the same universal pattern as committed `R18ALSEP` Theorem A; here it
is certified on the larger catalogue including nonabelian nontrivial cocycles
and the `Z4^2` complex cocycle (`C03`).

---

## 4. Wedderburn classification (centre dimension + explicit projective irreps)

### 4.1 Centre dimension and unique degree multiset

For `z = sum_g c_g u_g`, `z u_h = u_h z` gives for all `h, k`:
`alpha(k h^{-1}, h) c_{k h^{-1}} = alpha(h, h^{-1} k) c_{h^{-1} k}`.
Solving this exact linear system over `Q(zeta_n)` gives the centre dimension
`t`.  For each record, the multiset of positive integers `(d_1,...,d_t)` with
`sum d_i^2 = d` is computed by exact recursion and is **unique** for all 14
records (e.g. `d=16,t=4` forces `[2,2,2,2]`; `d=12,t=4` forces
`[1,1,1,3]`; `d=12,t=3` forces `[2,2,2]`).

### 4.2 Explicit projective representations

For every record we provide a complete set of explicit projective irreps
`satisfying rho(g)rho(h) = alpha(g,h)rho(gh)` on all `d^2` pairs, with
distinct characters and matrix-entry functions spanning the full `d`-dimensional
dual of `C^alpha[G]` (exact span rank `= d`).  Constructions:

- trivial cocycle: genuine characters/irreps of `C_6`, `S_3`, `Z_2xZ_4`,
  `D_4`, `Q_8` (quaternionic std2 over `Q(i)`), `A_4`, `Z_2xZ_6`, `Z_4^2`;
- twisted abelian: base projective rep built deterministically by breadth-first
  propagation `P(a+b) = alpha(a,b)^{-1} P(a)P(b)` from generator matrices,
  then twisted by genuine characters of `G`; first occurrences of distinct
  character tuples selected (`Z2Z4_nontriv` 2, `Z2Z6_nontriv` 3, `Z4Z4_wm1` 4);
  `Z4Z4_wi` uses one explicit 4-dim clock/shift projective rep over `Q(i)`;
- `D4_nontriv`: two spin irreps `r -> diag(zeta_8^{k}, zeta_8^{-k})`, `k=1,3`;
- `A4_nontriv`: three 2-dim spin irreps from `2T` twisted by the three 1-dim
  characters of `A_4` (field `Q(zeta_12)` contains `i = zeta_12^3` and
  `zeta_3 = zeta_12^4`).

All representation checks report 0 violations (`C04`).

---

## 5. Theorem PT — exact partial-transpose rank formula

> **Theorem PT.**  Let `G` be a finite group of order `d`, `alpha` a
> normalised unit-modulus 2-cocycle, and `C^alpha[G] ~= direct_sum_i M_{d_i}(C)`
> its Wedderburn decomposition.  For `T = T_{G,alpha}` and
> `P = rho_{01}^{T_1} = (Tr_{23}|T><T|)^{T_1}`,
> ```
> rank(P) = sum_i d_i^4 .
> ```

**Proof sketch (exact; finite certificates below).**

1. With basis `|a> ⊗ |b>` for parties 0,1,
   `rho_{01} = sum_{a,b,a',b'} alpha(a,b) conj(alpha(a',b')) delta_{ab,a'b'} |a><a'| ⊗ |b><b'|`,
   and partial transpose on party 1 gives
   ```
   P[(a,y),(a',z)] = alpha(a,z) conj(alpha(a',y)) delta_{a z, a' y}.
   ```
2. On the support `a z = a' y`, write `r = a^{-1} a' = z y^{-1}` so
   `a' = a r`, `z = r y`.  The cocycle identity
   `alpha(a,r) alpha(a r, y) = alpha(r,y) alpha(a, r y)` gives the simplified
   entry `P[(a,y),(a r, r y)] = alpha(a,r) conj(alpha(r,y))`.
3. Identify `C^G ⊗ C^G` with `A ⊗ A'` where `A = C^alpha[G]` (basis `u_x`)
   and `A' = C^{alpha^{-1}}[G]` (basis `v_y`).  Right multiplication on `A`
   satisfies `R_r^A(u_a) = alpha(a,r) u_{a r}` and left multiplication on `A'`
   satisfies `L_r^{A'}(v_y) = alpha(r,y)^{-1} v_{r y}`.  Hence
   `P = sum_{r in G} R_r^A ⊗ L_r^{A'}`.
4. Decompose `A ~= direct_sum_i End(V_i)` with irreducible projective reps
   `rho_i` and `A' ~= direct_sum_j End(W_j)` with irreps `sigma_j`.  The
   operator preserves each block `End(V_i) ⊗ End(W_j)` and acts there as
   `P_{ij}(X ⊗ Y) = sum_r (X rho_i(r)) ⊗ (sigma_j(r) Y)`.  As a matrix on the
   `d_i^2 d_j^2`-dimensional block, `P_{ij} = I_{V_i ⊗ W_j^*} ⊗ K_{ij}` with
   `K_{ij} = sum_r rho_i(r)^T ⊗ sigma_j(r)` acting on the `d_i d_j`-dimensional
   contracted space; hence `rank(P_{ij}) = d_i d_j rank(K_{ij})`.
5. By Schur orthogonality of matrix coefficients for irreducible projective
   representations of a finite group (equivalently of the twisted group algebra
   `A`, a semisimple algebra with antilinear involution; Waldron
   arXiv:1806.06067v1 Theorem 4.1 eq. (4.15)/(4.16), eq. (4.14)), `K_{ij}` is
   zero unless `sigma_j` is equivalent to the dual of `rho_i`, and in that
   case `K_{ij}` is a nonzero scalar times a permutation matrix of full rank
   `d_i^2 = d_i d_j` (since `d_j = d_i` for dual irreps).  The dual
   (contragredient) cocycle is
   `alpha^*(g,h) = alpha(h^{-1}, g^{-1}) = alpha(g,h)^{-1} * delta f(g,h)`
   with `f(g) = alpha(g,g^{-1})`; this exact identity (a direct consequence of
   the cocycle relation) was verified on all 14 declared records, so dual
   irreps of `A = C^alpha[G]` are projective irreps of the same cohomology
   class as `C^{alpha^{-1}}[G] = A'` and the block degrees of `A` and `A'` pair
   up degree-by-degree.  Summing the full-rank blocks gives `sum_i d_i^4`. ∎
   (The diagonal cocycle factors in the simplified entries can be removed by
   diagonal similarity of the basis `v_y`, which preserves rank.)

**Abelian specialisation.**  For finite abelian `G`, `C^alpha[G]` has `|R|`
blocks of size `d_alg = sqrt(d/|R|)`, so `sum_i d_i^4 = |R| (d/|R|)^2 =
d^2/|R|`, recovering the committed sibling formula `R18ALSEP` Theorem D.

**Exact certificates (`C05`).**  Direct exact PT rank (integer gcd-reduced
elimination for rational/real PT matrices; realification for `Q(i)`) on all 14
records:

| record | blocks | PT rank | `sum d_i^4` |
|---|---|---|---|
| `C6_triv` | `[1^6]` | 6 | 6 |
| `S3_triv` | `[1,1,2]` | 18 | 18 |
| `Z2Z4_triv` | `[1^8]` | 8 | 8 |
| `Z2Z4_nontriv` | `[2,2]` | 32 | 32 |
| `D4_triv` | `[1^4,2]` | 20 | 20 |
| `D4_nontriv` | `[2,2]` | 32 | 32 |
| `Q8_triv` | `[1^4,2]` | 20 | 20 |
| `A4_triv` | `[1,1,1,3]` | 84 | 84 |
| `A4_nontriv` | `[2,2,2]` | 48 | 48 |
| `Z2Z6_triv` | `[1^12]` | 12 | 12 |
| `Z2Z6_nontriv` | `[2,2,2]` | 48 | 48 |
| `Z4Z4_triv` | `[1^16]` | 16 | 16 |
| `Z4Z4_wm1` | `[2^4]` | 64 | 64 |
| `Z4Z4_wi` | `[4]` | 256 | 256 |

**PT separated pairs (`C10`).**  17 same-order pairs have different PT rank:
order 6: `C6_triv` (6) vs `S3_triv` (18); order 8: 8 pairs among PT values
`{8, 20, 32}` (the two equal pairs are `D4_triv/Q8_triv` both 20 and
`Z2Z4_nontriv/D4_nontriv` both 32); order 12: 5 pairs among `{12, 48, 84}`
(equal pair `A4_nontriv/Z2Z6_nontriv` both 48); order 16: 3 pairs among
`{16, 64, 256}`.  PT rank is an LU invariant, so each pair is non-LU.  It is
**not** GL-invariant (committed `R18AR-03` spectator-filter certificate
`4 -> 16`), so non-GL is proved separately in §8.

---

## 6. Theorem TD — twisted Frobenius determinant identity

Let `M_c[a,b] = alpha(a,b)` if `ab = c` else 0 (slices for partition
`{0,1}|{2,3}`), `M_lambda = sum_c lambda_c M_c`, i.e.
`M_lambda[a,b] = lambda_{ab} alpha(a,b)`, and `D_T(lambda) = det(M_lambda)`.

> **Theorem TD.**  For every finite group `G` and normalised unit-modulus
> 2-cocycle `alpha`,
> ```
> D_T(lambda) = eps * (prod_{b in G} alpha(b,b^{-1})) *
>               prod_{rho in Irr(C^{alpha^{-1}}[G])} det(rho(z_lambda))^{deg rho},
> ```
> where `eps = det(P_inv)` for the column permutation `b -> b^{-1}`, and
> `z_lambda = sum_{g in G} lambda_g u_g` in `C^{alpha^{-1}}[G]`.

**Proof.**  Permute columns `b -> b^{-1}`: define
`M'[a,b] = M_lambda[a, b^{-1}] = lambda_{a b^{-1}} alpha(a,b^{-1})`.  The
cocycle identity with `(x,y,z) = (a b^{-1}, b, b^{-1})` gives
`alpha(a,b^{-1}) = alpha(b,b^{-1}) alpha(a b^{-1}, b)^{-1}`, hence
```
M'[a,b] = alpha(b,b^{-1}) * lambda_{a b^{-1}} alpha(a b^{-1}, b)^{-1} = alpha(b,b^{-1}) N[a,b],
```
where `N` is the matrix (rows `a`, columns `b`) of left multiplication by
`z_lambda` on `C^{alpha^{-1}}[G]` (basis `u_g`, `u_g u_h = alpha(g,h)^{-1}
u_{gh}`).  Therefore `det(M') = (prod_b alpha(b,b^{-1})) det(N)`.  Since
`M' = M_lambda P_inv` with `det(P_inv) = eps in {+-1}`, we have
`det(M_lambda) = eps det(M')` (as `eps^{-1} = eps`).  By Wedderburn and the
projective group-determinant factorisation (Waldron Example 7.2 / Theorem 7.2),
`det(N) = prod_{rho in Irr(C^{alpha^{-1}}[G])} det(rho(z_lambda))^{deg rho}`.
∎

**Trivial cocycle.**  `alpha = 1`: `D_T(lambda) = eps prod_{rho in Irr(C[G])}
det(sum_g lambda_g rho(g))^{deg rho}`; after the column permutation this is
exactly the classical Frobenius group determinant
(Yamaguchi arXiv:1405.1900v1 Theorem 1/8; Theorem 2/12 for abelian groups).
For abelian bimultiplicative `alpha`, this reduces to the sibling
`R18AR` block formula (with `gamma = alpha^{-1}`; the diagonal scalar
`prod_b alpha(b,b^{-1})` equals `1` for the sibling's declared records).

**Exact certificates (`C06`).**  For each of the 14 records and 4 deterministic
rational probes, we compute exactly `det(M_lambda)`, `det(N)`,
`eps * prod * det(N)` and the full block-product RHS over `Q(zeta_n)`; all
identities hold, the inversion sign `eps` is `-1` for `S3_triv`, `D4_triv`,
`D4_nontriv`, `Q8_triv` and `+1` otherwise, and every record has at least one
probe with nonzero determinant.  For `Z4Z4_wi` the block factor uses the
conjugate clock/shift representation (projective irreps of
`alpha^{-1} = conj(alpha)`).

### 6.1 Determinant factor pattern ledger

From Theorem TD, `D_T = eps * prod_b alpha(b,b^{-1}) * prod_i f_i^{d_i}`
where `f_i = det(rho_i(z))` is homogeneous of degree `d_i`:
- **squarefree** iff all `d_i = 1` and the linear factors are distinct, i.e.
  iff `C^alpha[G]` is commutative (`G` abelian and `alpha` trivial in
  `H^2(G;C*)`);
- **guaranteed power exponent** `gcd_i d_i` (1, 2 or 4 for our records);
- **maximal irreducible-factor multiplicity lower bound** `max_i d_i`.

For every 2-dimensional block, `f_i` is a quadratic form in `d` variables; we
compute its exact symmetric coefficient matrix and its exact rank.  Rank 4
(checked for every `M_2` block in all records) implies `f_i` is irreducible
over `C` (a reducible quadratic form is a product of two linear forms and has
rank `<= 2`).  Distinct `M_2` blocks within a record have pairwise
non-proportional coefficient vectors.  Patterns:

| records | block degrees | pattern | squarefree | guaranteed exponent |
|---|---|---|---|---|
| `C6_triv`, `Z2Z4_triv`, `Z2Z6_triv`, `Z4Z4_triv` | `[1^d]` | `d` distinct linear factors | yes | 1 |
| `S3_triv` | `[1,1,2]` | 2 linear * `q^2` | no | 1 |
| `D4_triv`, `Q8_triv` | `[1^4,2]` | 4 linear * `q^2` | no | 1 |
| `Z2Z4_nontriv`, `D4_nontriv` | `[2,2]` | `q_1^2 q_2^2` distinct irreducible quadratics | no | 2 |
| `A4_nontriv`, `Z2Z6_nontriv` | `[2,2,2]` | `q_1^2 q_2^2 q_3^2` distinct irreducible quadratics | no | 2 |
| `Z4Z4_wm1` | `[2^4]` | `q_1^2 q_2^2 q_3^2 q_4^2` distinct irreducible quadratics | no | 2 |
| `A4_triv` | `[1,1,1,3]` | 3 linear * `Q^3` | no | 1 |
| `Z4Z4_wi` | `[4]` | `Q^4` | no | 4 |

Irreducibility/exact maximal exponent for `M_3`/`M_4` block determinants is
**not** claimed beyond the guaranteed exponent.

---

## 7. Exact `GF(2)` cocycle cohomology census

For each of the 8 groups we form the normalised `+-1` cocycle space over `F_2`
(free bits `(d-1)^2`, equations from all `d^3` triples) and the coboundary
subspace `q_f(g,h)=f(g)+f(h)+f(gh)`, `f(1)=0`, by exact bit-mask RREF.  `dim
Hom(G,F_2) = (d-1) - rank(B^2 map)`; `dim H^2(G;F_2) = dim Z^2 - dim B^2`;
the 2-torsion image dimension is `dim H^2(G;F_2) - dim Hom(G,F_2)`.

| group | order | free bits | dim Z^2 | dim B^2 | dim H^2(F_2) | dim Hom(G,F_2) | image dim | `+-1` classes | standard Schur order |
|---|---|---|---|---|---|---|---|---|---|
| `C_6` | 6 | 25 | 5 | 4 | 1 | 1 | 0 | 1 | 1 |
| `S_3` | 6 | 25 | 5 | 4 | 1 | 1 | 0 | 1 | 1 |
| `Z_2 x Z_4` | 8 | 49 | 8 | 5 | 3 | 2 | 1 | 2 | 2 |
| `D_4` | 8 | 49 | 8 | 5 | 3 | 2 | 1 | 2 | 2 |
| `Q_8` | 8 | 49 | 7 | 5 | 2 | 2 | 0 | 1 | 1 |
| `A_4` | 12 | 121 | 12 | 11 | 1 | 0 | 1 | 2 | 2 |
| `Z_2 x Z_6` | 12 | 121 | 12 | 9 | 3 | 2 | 1 | 2 | 2 |
| `Z_4 x Z_4` | 16 | 225 | 16 | 13 | 3 | 2 | 1 | 2 | 4 |

Interpretation: `+-1` cocycles realise the **2-torsion** subgroup of
`H^2(G;C*)`; for abelian `G`, `|H^2(G;C*)| = product_{i<j} gcd(n_i,n_j)`
(`C_6` 1, `Z_2 x Z_4` 2, `Z_2 x Z_6` 2, `Z_4^2` 4) while the `+-1` image has size
`|H^2[2]|`.  In particular `Z_4^2` has `H^2 = Z_4` (order 4) but `+-1`
cocycles realise only the order-2 subgroup `{1, w=-1}`; the order-4 class
`w=i` (`Z4Z4_wi`) is not representable by `+-1` cocycles.  For nonabelian
groups the `+-1` image matches the standard Schur multiplier orders
`S_3=1, D_4=2, Q_8=1, A_4=2`.  The universal coefficient sequence
`0 -> Ext^1(G_ab,F_2) -> H^2(G;F_2) -> Hom(H_2(G),F_2) -> 0` explains
`dim Ext^1 = dim Hom(G,F_2)` and the image dimension being the
`F_2`-rank of `H_2(G)`.

**Nontriviality certificates (`C07`).**  For the `+-1` records, exact
membership in the coboundary subspace: trivial records are coboundaries;
`Z2Z4_nontriv`, `D4_nontriv`, `A4_nontriv`, `Z2Z6_nontriv`, `Z4Z4_wm1` are
not.  For `Z4Z4_wi`, `alpha` takes value `i`, so we use the alternating
bicharacter `beta(a,b)=alpha(a,b)/alpha(b,a)`; its radical is `{(0,0)}` of
size 1 (nondegenerate), hence the cohomology class is nontrivial.  Abelian
beta radicals: `Z2Z4_nontriv` size 2, `Z2Z6_nontriv` size 3, `Z4Z4_wm1` size
4, `Z4Z4_wi` size 1; in each case the radical size equals the number of
Wedderburn blocks and `d_i = sqrt(d/|R|)`.

---

## 8. Single-copy rank ledger and restriction structure

### 8.1 Single-copy rank windows (`C08`)

Using `R(M_2)=7` (Strassen 1969 upper + Winograd 1971 lower), `R(M_1)=1`,
naive `R(M_3)<=27`, `R(M_4)<=49` (`M_4 ~= M_2 tensor M_2`) and
Alder–Strassen `R(A) >= 2 dim A - t(A)`:

| records | blocks | Alder–Strassen lower | upper | window |
|---|---|---|---|---|
| trivial abelian `[1^d]` | `[1^d]` | `d` | `d` | exact `d` |
| `S3_triv` | `[1,1,2]` | 9 | 9 | exact 9 |
| `D4_triv`, `Q8_triv` | `[1^4,2]` | 11 | 11 | exact 11 |
| `Z2Z4_nontriv`, `D4_nontriv` | `[2,2]` | 14 | 14 | exact 14 |
| `A4_nontriv`, `Z2Z6_nontriv` | `[2,2,2]` | 21 | 21 | exact 21 |
| `Z4Z4_wm1` | `[2^4]` | 28 | 28 | exact 28 |
| `A4_triv` | `[1,1,1,3]` | 20 | 30 | `[20,30]` |
| `Z4Z4_wi` | `[4]` | 31 | 49 | `[31,49]` |

15 same-order pairs have disjoint rank windows: order 6 (1: `6 < 9`), order 8
(8 pairs among exact `8 < 11 < 14`), order 12 (3: `12 < 21` x2 and
`12 < [20,30]`), order 16 (3: `16 < 28 < [31,49]` and `16 < [31,49]`).  The
pair `A4_triv` `[20,30]` vs `A4_nontriv`/`Z2Z6_nontriv` exact `21` is **not**
separated by rank.

### 8.2 `GL` invariance of `D_T` and full-rank singleton rigidity

For the partition `{0,1}|{2,3}`, local invertible maps `P_0,P_1` act on slices
by `M_c -> P_0 M_c P_1^T`, so the slice space `L(T)=span{M_c}` maps to
`P_0 L(T) P_1^T` and `D_T` changes by the nonzero scalar
`det(P_0) det(P_1)` and an invertible linear change of coordinates; invertible
`P_2,P_3` replace slices by invertible linear combinations and leave `L(T)`
unchanged (`R18AR-06`).  Hence the irreducible-factor degree multiset and
multiplicities (in particular the block-degree multiset, squarefree status,
guaranteed exponent and maximal multiplicity) are `GL^4` invariants.

> **Lemma (full-rank singleton rigidity; restated).**  Let `S,T` be
> same-format tensors with local dimensions `d` and singleton flattening ranks
> `rank_i(S)=rank_i(T)=d`.  If `S=(A_0 tensor ... tensor A_{n-1}) T` with
> linear `A_i`, then every `A_i` is invertible.

*Proof.*  Fix `i`, view the `i`-flattening of `T` as a full-row-rank
`d x D` matrix `M_T` with right inverse `R` (`M_T R = I_d`).  The `i`-flattening
of `S` is `M_S = A_i M_T C` for a product `C` of the other local maps, so
`d = rank(M_S) <= rank(A_i M_T) <= rank(A_i) <= d` and likewise
`rank(A_i) = rank(A_i M_T R) <= rank(A_i M_T)`; hence `rank(A_i)=d`. ∎

(We explicitly do **not** use the balanced 1-uniform rigidity lemma, which is
refuted by the invertible nonunitary stabilisers `diag(1,2)`, `diag(1,1/2)` of
`GHZ_3`/`GHZ_4`, sibling `R18AR-04`.)

Consequently, for two concise same-format records with different determinant
factor patterns (here different block-degree multisets), no restriction
`S <= T` or `T <= S` exists; they are non-`GL` and single-copy
restriction-incomparable.  The 17 same-order pairs with different block
multisets are certified (`C10`), exactly matching the 17 PT-separated pairs:
order 6 (1), order 8 (8), order 12 (5), order 16 (3).

### 8.3 Unseparated same-order pairs

The 3 same-order pairs with equal block degrees and equal PT rank are:
`D4_triv`/`Q8_triv` (`[1^4,2]`, PT 20), `Z2Z4_nontriv`/`D4_nontriv` (`[2,2]`,
PT 32), `A4_nontriv`/`Z2Z6_nontriv` (`[2,2,2]`, PT 48).  They are not separated
by tested invariants and are **not** claimed LU/GL-equivalent.  Committed
sibling text (`round17_regular` via `round18_gauge_reformulation`) records an
LU equivalence of `D4_triv`/`Q8_triv`; this lane does not reprove it.

---

## 9. Asymptotic spectral ledger (conditional on `omega`)

### 9.1 Exact formulas

For `A_{G,alpha}` (3-party multiplication tensor), with Wedderburn blocks
`M_{d_i}`: committed sibling `R18ALAS` / `R18MMD` gives
`Q~(A_{G,alpha}) = sum_i d_i^2 = |G|` exactly and
`R~(A_{G,alpha}) = sum_i d_i^omega` (Strassen 1987 `Q~(M_m)=m^2`; Strassen
1988 `R~(M_2)=2^omega`, `R~(M_m)=m^omega`, direct-sum theorem; CVZ Prop. 1.6).
For `T_{G,alpha}` (4-party), support and crossing flattening rank are both
`|G|^2`, so `R = border-rank = R~ = |G|^2` exactly; `Q~(T)` is open.

At `omega = 2` every form equals `sum_i d_i^2 = |G|`.  Under `omega > 2`, a
block with `d_i >= 2` gives `d_i^omega > d_i^2`, so `R~(A_{G,alpha}) > |G|`.
Exact forms for the 14 records:

| record | `R~(A_{G,alpha})` | at `omega=2` | `> |G|` iff `omega>2` |
|---|---|---|---|
| `C6_triv` | `6` | 6 | no (all blocks 1) |
| `S3_triv` | `2 + 2^omega` | 6 | yes |
| `Z2Z4_triv` | `8` | 8 | no |
| `Z2Z4_nontriv` | `2*2^omega` | 8 | yes |
| `D4_triv`, `Q8_triv` | `4 + 2^omega` | 8 | yes |
| `D4_nontriv` | `2*2^omega` | 8 | yes |
| `A4_triv` | `3 + 3^omega` | 12 | yes |
| `A4_nontriv`, `Z2Z6_nontriv` | `3*2^omega` | 12 | yes |
| `Z2Z6_triv` | `12` | 12 | no |
| `Z4Z4_triv` | `16` | 16 | no |
| `Z4Z4_wm1` | `4*2^omega` | 16 | yes |
| `Z4Z4_wi` | `4^omega` | 16 | yes |

17 same-order pairs have distinct `R~` forms (order 6: 1, order 8: 8, order 12:
5, order 16: 3).  For each order the distinct forms are strictly ordered for
`omega>2`:
- order 6: `6 < 2 + 2^omega` since `2^omega > 4`;
- order 8: `8 < 4 + 2^omega < 2*2^omega` since `4 < 2^omega`;
- order 12: `12 < 3*2^omega < 3 + 3^omega`: `2^omega > 4` gives the first,
  and `f(omega)=3+3^omega-3*2^omega` has `f(2)=0`,
  `f'(omega)=3^omega ln 3 - 3*2^omega ln 2`, `f''(omega)>0` for `omega>=2`
  (ratio `(3/2)^omega (ln 3)^2 / (3 (ln 2)^2) > 1` at `omega=2` and
  increasing), so `f(omega)>0` for `omega>2`;
- order 16: `16 < 4*2^omega < 4^omega=2^{2omega}` since `2+omega < 2omega`
  iff `omega>2`.

Because `omega > 2` is open (`2 <= omega < 2.371339`, carried from sibling
text), all strict separations here are **conditional**; otherwise the forms
collapse to `|G|`.

### 9.2 Unconditional statements

For every finite `G,alpha`, `<|G>|_3 <~ A_{G,alpha}` unconditionally (for
every spectral point `xi`, `xi(A)=sum_i xi(M_{d_i}) >= sum_i d_i^2 = |G|`, and
`xi(<|G>|_3)=|G|`; CVZ duality).  The reverse `A_{G,alpha} <~ <|G>|_3` holds
iff all `d_i=1` (i.e. `C^alpha[G]` is commutative, giving exact equivalence)
or `omega=2` (sibling `R18ALAS` Theorem E).  No unconditional distinct
asymptotic restriction class is claimed for any pair.

---

## 10. Honest negatives, open ledger and residual risks

**Honest negatives.**
1. No proof of `omega > 2`; no unconditional asymptotic restriction-class
   separation or spectral-point separator constructed.
2. `D4_triv/Q8_triv`, `Z2Z4_nontriv/D4_nontriv`, `A4_nontriv/Z2Z6_nontriv`
   are unseparated by PT rank, determinant pattern and single-copy rank; not
   claimed equivalent.
3. `A4_triv` rank window `[20,30]` overlaps the exact rank `21` of
   `A4_nontriv` and `Z2Z6_nontriv`; single-copy rank does not separate them.
4. PT rank is an LU-only invariant, not a GL invariant or monotone; we never
   use it to prove non-GL (sibling `R18AR-03` filter certificate).
5. The refuted balanced 1-uniform rigidity lemma (`R18AR-04`) is not used; we
   use full-rank singleton rigidity instead.
6. Irreducibility/exact maximal exponents for `M_3`/`M_4` block determinants
   are not claimed beyond the guaranteed power exponent `gcd_i d_i`.
7. `+-1` cocycles realise only the 2-torsion of `H^2(G;C*)`; the order-4
   `Z4^2` cocycle `w=i` is genuinely complex and handled over `Q(i)`.
8. Bounded finite computations certify finite facts only.

**Open problems.**
- `omega > 2`; equivalently strict asymptotic separation for the distinct
  `R~` forms / universal spectral separators.
- Exact `Q~` of the 4-party `T_{G,alpha}` (only `R~=|G|^2` and gauge upper
  bounds known).
- Exact `R(M_3)` in `[17,27]` and `R(M_4)` in `[31,49]`.
- Exotic universal spectral points (ALP26 abstract existence not evaluated).
- Full Schur multiplier / projective-representation classification beyond
  the declared groups of order `<=16`.
- LU/GL equivalence status of the 3 unseparated same-order pairs.
- General finite-group proof details of the PT formula rest on standard
  projective matrix-coefficient orthogonality; finite certificates cover only
  orders 6, 8, 12, 16.

**Residual risks.**
- External theorems (Waldron 2018 preprint, CVZ17, Yamaguchi 2014 preprint,
  Alder–Strassen 1981, Strassen 1969/1987/1988, Winograd 1971) are cited, not
  reproved from first principles; only exact statements and small consequences
  are used.
- Some metadata are carried from committed sibling notes or search snippets
  (Alder–Strassen, Strassen, Winograd, Gordienko–Schnabel, Cheng, GroupNames)
  rather than freshly fetched; recorded honestly in `primary_sources`.
- The symbolic PT proof uses orthogonality of projective matrix coefficients
  and a dual-cocycle identification (`alpha^*` cohomologous to `alpha^{-1}`);
  direct exact ranks certify only the declared 14 records.
- Determinant identity probes (4 deterministic rational vectors per record)
  are finite sanity checks of the symbolic Theorem TD; full symbolic polynomial
  expansion is not performed for `d > 12`.
- No priority/novelty over cited authors or committed sibling lanes is
  claimed; absence of a literature hit for the `sum_i d_i^4` PT formula is
  not a proof of novelty.
- No physics/quantum/graph or completed-theory interpretation is claimed.

---

## 11. Primary sources (exact versions, URLs, theorem labels, response ids)

Full metadata and ASCII snippet SHA-256 hashes are in
`data/results.json` (`primary_sources`); snippets are declared ASCII
transcriptions and hashes cover the declared ASCII string, not remote bytes.

1. **WALDRON18** — Shayne Waldron, *The Fourier transform of a projective
   group frame*, `arXiv:1806.06067v1` [math.RT] (14 Jun 2018, 26 pp.;
   preprint), <https://arxiv.org/abs/1806.06067>,
   <https://arxiv.org/html/1806.06067v1>; responses `my0zglrq5q4r6d`,
   `my0zgob9qm86if`.  Used: Definition 3.1 `(G,alpha)`-matrices; Lemma 3.1;
   Theorem 4.1 eq. (4.15)/(4.16) orthogonality of projective representation
   coordinates and eq. (4.14) `|G| = sum_rho d_rho^2`; eq. (5.17); Theorem 7.2
   and Example 7.2 determinant factorisation
   `det(M_alpha(nu)) = prod_{rho in R} det((F_alpha nu)_rho)^{d_rho}`.
2. **CVZ17** — Matthias Christandl, Peter Vrana, Jeroen Zuiddam, *Universal
   points in the asymptotic spectrum of tensors*, `arXiv:1709.07851v3`
   (26 May 2018); J. Amer. Math. Soc. 36(1) (2023) 31–79; DOI
   `10.1090/jams/996`; <https://arxiv.org/abs/1709.07851>,
   <https://arxiv.org/html/1709.07851v3>; responses `my0zgm0okff24s`,
   `my0zgtfqoxkot6`.  Used: §1.1 restriction preorder and asymptotic
   restriction with `n+o(n)`; §1.2 / Theorem 1.1 spectral points; Example 1.4
   gauge points; §1.3 quantum functionals `F_theta = 2^{E_theta}`.
3. **YAMAGUCHI14** — Naoya Yamaguchi, *Factorization of group determinant in
   some group algebras*, `arXiv:1405.1900v1` [math.RT] (8 May 2014, 22 pp.;
   preprint), <https://arxiv.org/abs/1405.1900>,
   <https://arxiv.org/html/1405.1900v1>; responses `my0zglw5gp1cqu`,
   `my0zgp21leuli5`.  Used: Theorem 1 / Theorem 8 (Frobenius group
   determinant); Theorem 2 / Theorem 12 (abelian); Theorem 20 (dihedral and
   generalized quaternion determinants).
4. **ALDER_STRASSEN81** — A. Alder, V. Strassen, *On the algorithmic
   complexity of associative algebras*, Theoret. Comput. Sci. 15(2) (1981)
   201–211, DOI `10.1016/0304-3975(81)90070-0`.  Used:
   `R(A) >= 2 dim A - t(A)`.  Metadata carried from committed sibling notes.
5. **STRASSEN69** — V. Strassen, *Gaussian elimination is not optimal*,
   Numer. Math. 13 (1969) 354–356, DOI `10.1007/BF02165411`.  Used:
   `R(M_2) <= 7`.  Metadata carried.
6. **WINOGRAD71** — S. Winograd, *On multiplication of 2 x 2 matrices*,
   Linear Algebra Appl. 4 (1971) 381–388, DOI
   `10.1016/0024-3795(71)90009-7`.  Used: `R(M_2) >= 7`.  Metadata carried.
7. **STRASSEN87_88** — V. Strassen, *Relative bilinear complexity and matrix
   multiplication*, J. reine angew. Math. 375/376 (1987) 406–443; *The
   asymptotic spectrum of tensors*, J. reine angew. Math. 384 (1988) 102–152,
   DOI `10.1515/crll.1988.384.102`.  Used: `Q~(M_m)=m^2`, `R~(M_2)=2^omega`,
   direct-sum theorem.  Metadata carried via committed sibling notes.
8. **GORDIENKO_SCHNABEL17** — A. Gordienko, O. Schnabel, *On weak equivalences
   of gradings*, `arXiv:1704.07170v2` (11 May 2018); J. Algebra 501 (2018)
   435–495; DOI `10.1016/j.jalgebra.2018.01.009`.  Used: Section 2.1
   normalised 2-cocycle and twisted group algebra definitions.  Background.
9. **CHENG14** — Chuangxun Cheng, *A character theory for projective
   representations of finite groups*, Linear Algebra Appl. 469 (2015) 230–242;
   DOI `10.1016/j.laa.2014.11.027`.  Search-snippet context only (not fetched);
   not a proof premiss.
10. **GroupNames (search snippet)** — <https://www.people.maths.bris.ac.uk/~matyd/GroupNames/characters.html>,
    search response `my0zggtta0454m`, context for Schur multiplier table
    `S_3=1, D_4=2, Q_8=1, A_4=2`; exact `GF(2)` dimensions computed here.
11. **Committed sibling lanes read as committed text only (no imports):**
    `round18_algebraic_sep` (universal profiles, abelian PT formula `|G|^2/|R|`,
    `F_2^r` cocycle counts); `round18_algebraic_restriction` (slice determinant
    `GL` invariant; refutation of balanced-1-uniform rigidity; full-rank
    singleton rigidity); `round18_algebraic_asymptotic` (`Q~(A)=|G|`,
    `R~(A)=sum d_i^omega`, `omega` equivalence); `round18_mm_decouple`
    (`omega` dichotomy, single-copy slice constraints); `round18_moment_asymptotic`
    (moment-polytope determination hierarchy); `round18_source_novelty`
    (primary-source audit conventions).

---

## 12. Deterministic reproduction and test coverage

`python3 -m experiments.round18_group_cocycle2.run_all` writes canonical sorted
`data/results.json` (exact strings/ints/bools/lists/dicts only, no floats, no
`Fraction(` text) and `manifest.json` (SHA-256 of `results.json`, owned source
files, `notes.md`, `claims.tsv` and the test file; `check_count`,
`claim_count`, `results_bytes`).  The runner executes 12 deterministic checks
(`C01`–`C12`) with 0 failures in about 25 s; claims `R18GC2-01`–`R18GC2-16`.

`tests/test_round18_group_cocycle2.py` checks: schema/prefix/owner/round and
manifest hashes against committed files; deterministic rebuild equality with
the committed `results.json`; claims schema (9 columns, 16 claims, allowed
statuses, prefix/owner/round); no floats/complex literals, forbidden imports
(numpy/scipy/random/time/datetime/math) or sibling imports in lane modules; no
`Fraction(` in results JSON; all 12 checks pass; and independent recomputation
of representative group/cocycle facts, lattice profiles, Wedderburn centre/
degree data, the PT rank formula on selected records, the determinant identity
on selected probes, `GF(2)` cohomology dimensions, rank windows and conditional
asymptotic forms.
