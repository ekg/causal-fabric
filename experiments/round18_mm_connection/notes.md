# Round-18 lane `round18_mm_connection` — matrix multiplication, `omega`, and geometric/tensor separation

Owner `round18-mm-connection` · round 18 · claim prefix `R18MM-` · lane directory
`experiments/round18_mm_connection/` · test file `tests/test_round18_mm_connection.py`.

Commands:

```bash
python3 -m experiments.round18_mm_connection.run_all
python3 -m pytest -q tests/test_round18_mm_connection.py
```

All central arithmetic is exact: Python integers and `fractions.Fraction`.
There is no floating point, no randomness, no wall-clock value and no
sibling-lane import in `core.py`, `sections.py`, `run_all.py`,
`data/results.json` or `manifest.json`. Bounded exact computations certify
finite identities, ranks, profiles and boxes only; every asymptotic statement
below is either a symbolic proof of this lane or an explicitly cited theorem.

**Startup web-search verification.** `web_search` / `fetch_content` were
executed before any lane file was edited. Startup `web_search` response ids:
**`my0rs57crajt2z`** (Landsberg border rank, Strassen 7-term, subrank of
`M_2`) and **`my0rs3q1c0dx3h`** (matrix multiplication exponent, graph-tensor
paper, GHZ distillation theorem). Follow-up `web_search` response ids:
`my0rslbhjdatd3`, `my0rtddfomrmgf`, `my0rwfvlvndqrd`, `my0rxr4mskyo7p`,
`my0s4hdmz4ijof`. `fetch_content` response ids: `my0rscih0asvmv`
(Landsberg abstract), `my0rvxnqdouyoy` (KMZ20 PDF),
`my0s4cka0nrfm8` (Landsberg v3 PDF), `my0s4bl3dmiehg` (VVWXZ24 abstract),
`my0s4nnv40zfvi` (CVZ_GRAPH PDF), `my0s4ma6b4kw1t` (VC17 abstract),
`my0s4m3uvna8l1` (VZ26 abstract), `my0s535ms2e69h` (CVZ PDF),
`my0s51mfl1kwnd` (Alman–Li abstract), `my0rw6mqv78vz9` (aiXiv record,
non-primary; corresponding PDF host was unreachable). Exact versions, URLs and
theorem numbers are in Section 11.

Status labels: **proved** (symbolic proof in these notes plus exact
certificates), **independently reproduced** (named external theorem with exact
version / theorem number and exact finite certificate), **conjectural/open**,
**refuted**. No priority over Strassen, Landsberg, Alder–Strassen, VC17, CVZ,
CVZ_GRAPH, KMZ20, VVWXZ24 or committed Round-17 lanes is claimed.

---

## 0. Short verdict

1. **Structural identifications (Theorem 1).** `M_2 = T_2(C_3)` and
   `K_4 = T_2(C_4)` up to an explicit local bit swap at party 0, and
   `M_2 ⊗ M_2 = M_4` under the exact Kronecker relabeling
   `((i_1,j_1),(i_2,j_2)) ↦ (2i_1+i_2, 2j_1+j_2)`. Uses: `T_n(C_3)` is the
   `n×n` matrix multiplication tensor `〈n,n,n〉` (CVZ_GRAPH Example 1.1.2).
2. **New exact single-copy subrank theorem `Q(M_2)=2` (Theorem 3).** The
   `A`-slice space of `M_2` is exactly `P^{-1}(I_2⊗N)` so every nonzero slice
   has rank `2` or `4`. A rank-1 reduction of `<3>_3 ≤ M_2` is impossible: the
   3-space of diagonal target slices cannot lie in `B S C^T`. Proof by rank-one
   factorization of `N_p` and a two-cover contradiction; detailed in Section 3.
   Combined with the certified box `<2>_3 ≤ M_2` and exhaustive `n=1` monomial
   box maximum `2`, this gives `Q(M_2)=2` exactly. **`Q(M_2)=2 < 3 = Q̄(M_2)`**
   (border subrank `3` is the KMZ20 Theorem 2/3 value `⌈3m²/4⌉` at `m=2`).
3. **Exact rank and border rank `R(M_2)=R̄(M_2)=7` (Theorem 4).** Own exact
   Strassen 7-term certificate `R(M_2) ≤ 7`; own slice-space argument gives
   `R(M_2) ≥ 5`; Landsberg Theorem 4.1 (`rank(M_A) ≥ 2 dim A − 1` for simple
   algebra `A`, fetched) gives `≥ 7`; Landsberg's title theorem gives border
   rank `7`.
4. **Exact asymptotic endpoints and omega bracket (Theorem 5).**
   `Q~(M_2)=4` and `R~(M_2)=2^ω`, so `Δ(M_2)=[4,2^ω]` and
   `Δ(Δ_4)=[4,4]`. With the cited VVWXZ24 upper bound
   `ω ≤ 2.371552 = 2371552/1000000 < 3`, exact exponent arithmetic gives
   `4 ≤ 2^ω ≤ 2^{2371552/1000000} < 8 < 16 = R~(K_4)`.
5. **Conditional spectral / geometric-price equivalence (Theorem 6).** For
   fixed order `k=3`, a universal spectral point separates `Δ_4` and `M_2`
   iff `ω>2`; via the committed sibling text `round17_realize` Theorems 2–3
   (3-party), a GP1–GP7 finite-metric price separator exists iff `ω>2`.
   Conditional only on `Q~(M_2)=4`, `R~(M_2)=2^ω` and the cited realization
   theorem. No proof of `ω>2` is given or claimed.
6. **Resource-model decoupling (Theorem 7).** Single-copy invariants separate
   `Δ_4` and `M_2` **unconditionally**: `Q(Δ_4)=4 > 2=Q(M_2)`,
   `R(Δ_4)=4 < 7=R(M_2)`, border rank `4<7`. The `ω>2` barrier is exactly the
   cost of requiring a multiplicative (spectral/GP1–GP7) resource model.
   We certify that `M_2 = 〈2,1,1〉⊗〈1,2,1〉⊗〈1,1,2〉`, each factor having
   `Q=Q~=1`, `R=R~=2`, so `Q`, `Q~`, `R` and `R~` all fail multiplicativity.
7. **Party count and geometry do not decouple (Theorem 8).** Padding
   `M_2⊗〈1〉` and `Δ_4⊗〈1〉` gives 4-party tensors with identical complete
   labeled flat profile `[4,4,4,1,4,4,4]` (supports `8` vs `4`); every spectral
   point satisfies `φ(T⊗〈1〉)=φ(T)`, so separation remains iff `ω>2`. Any
   GP1–GP7 finite-metric geometry remains equivalent to a spectral point; the
   GP8 uniform perimeter identity `e_{01}+e_{02}+e_{12}=2` holds (`e=2/3`),
   but the uniform singleton quantum functional is blind (value `4` on both).
8. **Open decoupling routes (Theorem 9).** Fixed-order `k=4` matched flat
   pairs (`OA±`, `T_trivial/T_pauli`) have `R~=16` exact and open `Q~` in
   `[3,4]` / `[√5,4]`; no separator and no implication to/from `ω>2` is known.
   Within graph tensors, bipartite `G` has exact `R~=2^{maxcut}` (`C_4` gives
   `Δ(K_4)=[4,16]`); `C_3` strictness beyond the max-cut gauge `4` is exactly
   `ω>2`, while `C_5` (`16≤R~≤32`) and complete `K_4` (`16≤R~≤64`) are open.
   Unmatched 3-party pairs `Y_3/M_2` and `W_3/M_2` separate without `ω`
   (`Δ(Y_3)=[3,3]`, `Δ(W_3)=[3/2^{2/3},2]` disjoint from `[4,2^ω]`) but are
   not information-invisible.
9. **Honest negatives.** No `ω>2` proof; no unconditional spectral/GP separator
   for any matched complete-bipartite-spectrum pair; class K (gauge + singleton
   quantum functionals) is blind on `Δ_4/M_2`; party-count padding and
   GP1–GP7 geometry do not decouple; only abandoning multiplicativity
   (single-copy `Q`, `R`, border rank) decouples; search-index summaries
   conflicted on `Q(M_2)` (one claimed `3`), and a 2026 preprint indexed as
   arXiv:2612.04515 / aiXiv:2612.07631 could not be fetched (DNS failure), so
   no relation to it is asserted.

---

## 1. Definitions, fields and caps

- A `k`-tensor `T ∈ V_1⊗...⊗V_k`; restriction `S ≤ T` iff
  `S = (A_1⊗...⊗A_k)T`. Unit tensor `〈r〉_k = Σ_{j=1}^r e_j^{⊗k}`.
  Single-copy rank `R`, subrank `Q`, border rank `R̄`, border subrank `Q̄`;
  asymptotic `R~(T)=lim_n R(T^{⊗n})^{1/n}`, `Q~(T)=lim_n Q(T^{⊗n})^{1/n}`.
- Universal spectral points `φ`: restriction monotone, additive under direct
  sum, multiplicative under tensor product, normalised `φ(〈r〉_k)=r`
  (CVZ arXiv:1709.07851v3 Theorem 1.1, Proposition 1.6; STR88 Theorem 3.8):
  `Q~(T)=min_φ φ(T)`, `R~(T)=max_φ φ(T)`. `Δ(T)=[Q~(T),R~(T)]`
  (VZ26 Theorem 1.1).
- Gauge points (cut/flattening ranks) are universal spectral points
  (CVZ Example 1.4; STR88 Eq. 3.10). Singleton quantum functionals `F^θ`
  (`θ` in the singleton probability simplex) are universal spectral points
  (CVZ Theorem 3.30, Corollary 3.31); for a balanced tensor (all one-party
  marginals proportional to the identity) of local dimensions `d_i`,
  `F^θ(T) = ∏_i d_i^{θ_i}` (uniform value `D` when all `d_i=D`).
- Matrix multiplication tensor `M_n = T_n(C_3) = 〈n,n,n〉 = Σ_{i,j,k} |(i,j),(j,k),(k,i)〉`
  with labels `a=ni+j`, `b=nj+k`, `c=nk+i` and local dimension `n²` each.
  Rectangular format `〈n,m,p〉` has local dimensions `(nm,mp,pn)` and support
  `(im+j, jp+k, kn+i)`. `ω = ω(T(C_3))` is the matrix multiplication exponent
  (CVZ_GRAPH Definition 1.1.22).
- Graph tensor `T_n(G)`: vertices are parties, each edge carries a colour in
  `[n]`, and each party label is the tuple of incident edge colours in sorted
  edge-index order (CVZ_GRAPH Definition 1.1.1). `T_2(G)` is denoted `T(G)`.
  `g(G)` = min-cut size, `f(G)` = max-cut size (CVZ_GRAPH Example 1.1.21).
- Fields: exact finite certificates over `Q`; asymptotic/spectral statements
  over `C` via the cited theorems. Caps (`results.json.parameters.caps`):
  14 catalog tensors, 6 graph tensors, 2 group tensors, exhaustive `n=1`
  monomial box search 3375 boxes (cap 20000, not hit), max flattening matrix
  dimension 64, exact Gram-flatness limit 64. Bounded computations certify
  finite facts only.

---

## 2. Theorem 1 — exact structural identifications

**Theorem 1.** (a) With labels `a=2i+j`, `b=2j+k`, `c=2k+i`, the graph tensor
`T_2(C_3)` equals `M_2` after the local bit swap `(0,2,1,3)` on party 0.
(b) `T_2(C_4)` equals `K_4 = Σ_{i,j,k,l∈{0,1}} |(i,j),(j,k),(k,l),(l,i)〉`
after the same local bit swap `(0,2,1,3)` on party 0. (c) Under the Kronecker
label map `((i_1,j_1),(i_2,j_2)) ↦ (2i_1+i_2, 2j_1+j_2)` on every party,
`M_2 ⊗ M_2 = M_4` exactly (support 64, local dimensions 16).

*Proof.* Direct support comparison from CVZ_GRAPH Definition 1.1.1 / Example
1.1.2; exact arrays checked in `core.build_identities`. For `T_2(C_3)`: vertex
0 sees edges `[(0,1),(2,0)]` with colours `(c_0,c_2)`, vertex 1 sees
`[(0,1),(1,2)]` with `(c_0,c_1)`, vertex 2 sees `[(1,2),(2,0)]` with
`(c_1,c_2)`. Setting `(c_0,c_1,c_2)=(j,k,i)` matches `M_2` literally on
parties 1,2 and with swapped bits on party 0. `T_2(C_4)` similarly matches the
prior `K_4` labeling on parties 1,2,3 and with party-0 bit swap. The
Kronecker identity is the standard block-matrix multiplication relabeling
`M_2⊗M_2 = M_4`. ∎

*Certificates.* `data/results.json: identities` (`exact_equality` flags all
true; support/dims/profile records).

---

## 3. Theorem 3 — exact single-copy subrank `Q(M_2)=2`

First the slice structure:

**Theorem 2 (slice block identity).** Let `S_a` be the four `A`-slices of
`M_2`, each a `4×4` matrix indexed by `(B,C)`. For coefficients
`c=(c_0,c_1,c_2,c_3)`, the matrix `S(c)=Σ_a c_a S_a`, after permuting rows
by `(0,2,1,3)` and leaving columns in order, equals `blockdiag(N,N)` with
`N=[[c_0,c_2],[c_1,c_3]] = I_2⊗N`; hence

```
rank S(c) = 2 rank([[c0,c2],[c1,c3]])  ∈ {0,2,4},
```

so every nonzero `A`-slice of `M_2` has rank `2` or `4`; no rank-1 matrix lies
in the `A`-slice space. Consequently any rank decomposition of `M_2` needs at
least 5 terms (`R(M_2) ≥ 5`): a rank-4 decomposition would span the
4-dimensional slice space by four rank-one slice matrices.

*Proof.* The four basis slice supports are `S_0: {(0,0),(1,2)}`,
`S_1: {(2,0),(3,2)}`, `S_2: {(0,1),(1,3)}`, `S_3: {(2,1),(3,3)}`; row
permutation `(0,2,1,3)` sends the generic matrix to `blockdiag(N,N)`. Exact
on all four basis matrices in `core.m2_slice_block_identity`. For the last
sentence: if `M_2 = Σ_{t=1}^4 a_t⊗b_t⊗c_t`, then the `A`-slice space is
contained in `span{b_t c_t^T}`, which is 4-dimensional and spanned by rank-one
matrices; it would therefore contain a nonzero rank-one matrix, contradiction.
∎

**Theorem 3.** `Q(M_2) = 2` over any field.

*Lower bound.* The monomial box `<2>_3 ≤ M_2` is certified by coordinate
subsets `S_1=[0,1]`, `S_2=[0,3]`, `S_3=[0,2]` (inside terms
`(0,0,0)`, `(1,3,2)`, coefficients `1`). Exhaustive `n=1` monomial box search
over all nonempty subsets checks 3375 box families and returns maximum `2`
(16 boxes of size 2).

*Upper bound (new proof).* Suppose `<3>_3 ≤ M_2`, i.e. there are linear maps
`A,B,C : C^4 → C^3` with `(A⊗B⊗C)M_2 = 〈3〉_3 = Σ_{p=1}^3 e_p⊗e_p⊗e_p`.

1. **Slice-space reduction.** Let `S ⊂ M_4(C)` be the 4-dimensional `A`-slice
   space of `M_2`. The `A`-slices of the target are the diagonal matrices
   `D = span{E_{11},E_{22},E_{33}}`. Restriction gives
   `D ⊆ { B M C^T : M ∈ S }`. Since `I_3 = E_{11}+E_{22}+E_{33} ∈ D ⊆ B S C^T`
   and `rank(I_3)=3`, we must have `rank B = rank C = 3`.
2. **Block form.** By Theorem 2 write `S = { P (I_2⊗N) P^{-1}? }`; precisely
   `M = P^{-1}(I_2⊗N)` for the row permutation `P` of order `[0,2,1,3]` and
   `N ∈ M_2(C)` arbitrary. Set `B' = B P^{-1}` (still rank 3) and `V = C^T`
   (4×3 rank 3). Then there exist `N_1,N_2,N_3 ∈ M_2(C)` with
   `B'(I_2⊗N_p)V = E_{pp}` for `p=1,2,3`.
   Note: `I_2⊗N` acts as the identity on the block index and as `N` on the
   internal 2-dimensional coordinate. Write `b` for the nonzero vector
   spanning `ker B'` (1-dimensional), and `W_V = im V ⊂ C^4` (3-dimensional).
3. **Each `N_p` has rank 1.** If `rank N_p=2`, then `I_2⊗N_p` is invertible,
   so `(I_2⊗N_p)(W_V)` is 3-dimensional. Then
   `rank B'(I_2⊗N_p)V = 3 − dim((I_2⊗N_p)(W_V) ∩ span{b}) ≥ 2`,
   contradicting `rank E_{pp}=1`. Also `N_p ≠ 0`; hence `rank N_p=1`.
   Factor `N_p = u_p v_p^T` with nonzero `u_p,v_p ∈ C^2`.
4. **Rank-one factorization and the two-cover contradiction.** Using
   `I_2⊗N_p = (I_2⊗u_p)(I_2⊗v_p^T)`, put
   `A_p = B'(I_2⊗u_p)` (3×2) and `C_p = (I_2⊗v_p^T)V` (2×3). Then
   `E_{pp}=A_p C_p` has rank 1. Both `A_p,C_p` are nonzero, so
   `rank A_p, rank C_p ∈ {1,2}`; by the Sylvester inequality
   `1 = rank(A_p C_p) ≥ rank A_p + rank C_p − 2`, at least one of
   `rank A_p`, `rank C_p` equals 1.
   - *At most one `p` has `rank A_p=1`.* Let
     `Q(u)=im(I_2⊗u)=C^2_{block}⊗span(u)` (2-dimensional). Since `A_p` is the
     restriction of `B'` to `Q(u_p)`, `rank A_p=1` forces
     `b∈Q(u_p)`. If `rank A_p=rank A_q=1` with `p≠q`, then
     `b∈Q(u_p)∩Q(u_q)≠{0}`; for independent `u_p,u_q`, `Q(u_p)∩Q(u_q)=0`,
     so `u_p,u_q` are dependent and `Q(u_p)=Q(u_q)`. Then `B'` maps this
     common 2-plane to a single line; but `rank A_p=1` and
     `A_p C_p=E_{pp}` force that line to be `span(e_p)`, and similarly
     `span(e_q)`, contradiction.
   - *At most one `p` has `rank C_p=1`.* Let
     `K(v)=ker(I_2⊗v^T)=C^2_{block}⊗v^{⊥}` (2-dimensional, `v^{⊥}` a line in
     `C^2`). `rank C_p = dim W_V − dim(W_V∩K(v_p)) ∈ {1,2}`, with equality
     `rank C_p=1` iff `K(v_p)⊆W_V`. If `rank C_p=rank C_q=1`, then
     `K(v_p),K(v_q) ⊆ W_V` and
     `dim(K(v_p)∩K(v_q)) ≥ 2+2−3=1`. But
     `K(v_p)∩K(v_q)=C^2_{block}⊗(v_p^{⊥}∩v_q^{⊥})`, which is `{0}` for
     independent `v_p,v_q`; hence `v_p,v_q` are dependent, so
     `I_2⊗v_p^T` and `I_2⊗v_q^T` are proportional and `C_p ∝ C_q`. Since
     `rank C_p=1` and `A_p C_p=E_{pp}`, the row space of `C_p` is
     `span(e_p^T)`; proportionality gives `span(e_p^T)=span(e_q^T)`,
     contradiction.
   Therefore at most one `p` is covered by the `A`-rank-1 branch and at most
   one by the `C`-rank-1 branch, covering at most two of `p=1,2,3` — impossible.
   ∎

*Certificate and proof-status note.* The slice block identity and rank formula
are checked exactly in `core.m2_slice_block_identity`
(`block_identity_on_basis=true`, `rank_formula_samples_ok=true`); the
contradiction of steps 3–4 is the symbolic proof in this section (the only
finite checks are exact field-rank lemmas; no finite scan is promoted to the
asymptotic/universal statement). `Q(M_2)=2` also implies the elementary upper
bound `Q(M_2)≤2` independently of the KMZ20 geometric-rank bound `Q≤3`.

---

## 4. Theorem 4 — exact rank, border rank and border subrank of `M_2`

**Theorem 4.** (a) `R(M_2)=7` and `R̄(M_2)=7` over `C` (and `Q`).
(b) `Q̄(M_2)=3` (KMZ20 Theorem 2/3); hence `Q(M_2)=2<3=Q̄(M_2)`.
(c) `Q_M(M_2)=2` by the exhaustive `n=1` monomial box search, and
Theorem 3 forbids `<3>_3 ≤ M_2` for arbitrary (not only monomial) local maps.

*Proof.* (a) `R≤7` is the exact Strassen 7-term certificate
`core.strassen_identity`: seven rank-one terms with integer entry vectors
`u_r,v_r,w_r` (explicitly the standard `p_1,...,p_7` formulas; the weights
`w_r` are recorded in `core.STRASSEN_TERMS`) sum to `M_2` coefficient-wise.
`R̄≤R≤7`. Lower: Landsberg arXiv:math/0407224v3 Theorem 4.1 (fetched) proves
for every simple algebra `A` that the rank of its multiplication operator is
at least `2 dim A − 1`; for `A=M_2(C)`, `dim A=4`, giving `R≥7`. The title
theorem of the same paper proves `M_2 ∉ σ_6(Seg(P^3×P^3×P^3))`, i.e.
`R̄≥7`. Our independent slice argument gives `R≥5` without algebra theory.
(b) KMZ20 arXiv:2002.09472 / LIPIcs CCC 2020 35:1–35:21 Theorem 2
(`Q̄(T) ≤ GR(T)`) and Theorem 3 (`Q̄(〈m,m,m〉)=GR(〈m,m,m〉)=⌈3m²/4⌉`) give at
`m=2` `Q̄(M_2)=3`; Theorem 1 gives `Q(M_2) ≤ GR(M_2)=3`, and our Theorem 3
sharpens this to `Q(M_2)=2`. ∎

*Certificates.* `core.strassen_identity` (`equal_to_M2=true, terms=7`);
`core.m2_slice_rank_one_free`; `results.json: m2_bounds.M2_rank_data` and
`M2_exact_subrank`.

---

## 5. Theorem 5 — exact asymptotic endpoints of `M_2` and omega bracket

**Theorem 5.** (a) `Q~(M_2)=4`. (b) `R~(M_2)=2^ω`. Hence
`Δ(M_2)=[4,2^ω]` and `Δ(Δ_4)=[4,4]`. (c) Using the cited bound
`ω ≤ 2.371552 = 2371552/1000000` (VVWXZ24 abstract), exact arithmetic gives

```
4 ≤ 2^ω ≤ 2^{2371552/1000000} < 8 < 16 = R~(K_4).
```

*Proof.* (a) By Theorem 1 `M_2=T_2(C_3)`; CVZ_GRAPH Example 1.1.2 and
Theorem 1.1.37 (= VC17 Theorem 1) give `q(T(G))=g(G)` for every graph `G`, so
`q(T(C_3))=g(C_3)=2`; by CVZ_GRAPH Proposition 1.1.16
`Q~=2^{q}=2^2=4`. (b) CVZ_GRAPH Definition 1.1.22 sets `ω=ω(T(C_3))`, and
Proposition 1.1.16 gives `2^ω = lim_N R(T(C_3)^{⊗N})^{1/N}`. Since
`T_2(C_3)^{⊗N} = T_{2^N}(C_3) = M_{2^N}` (iterating Theorem 1(c)),
`R~(M_2)=lim_N R(M_2^{⊗N})^{1/N}=lim_N R(M_{2^N})^{1/N}=2^ω`.
(c) `ω≥2` is the standard flattening bound (CVZ_GRAPH Theorem 1.1.23). The
VVWXZ24 abstract states `ω≤2.371552`. Exact integer comparison
`2371552 < 3000000` gives `2371552/1000000<3`, and monotonicity of `x↦2^x`
gives `2^ω≤2^{2371552/1000000}<2^3=8`. `R~(K_4)=16` is recorded in
Theorem 9 below. ∎

*Certificates.* `results.json: m2_bounds.M2_endpoints`,
`omega_certificates`; exact rational comparisons (`W_OMEGA_UPPER` stored both
as `2371552/1000000` and simplified `74111/31250`).

---

## 6. Theorem 6 — conditional equivalence of geometric/spectral separation and `ω>2`

**Theorem 6.** Fix order `k=3`. For `Δ_4=〈4〉_3` and `M_2`:

1. There exists a universal spectral point `φ` with `φ(M_2)≠φ(Δ_4)` iff
   `ω>2`.
2. There exists a GP1–GP7 finite-metric geometric-price separator for
   `Δ_4,M_2` (in the sense of committed sibling text `round17_realize`
   Theorems 2–3) iff `ω>2`.

*Proof.* Every spectral point has `φ(〈4〉_3)=4` by normalization. By
Theorem 5, `φ(M_2)≥Q~(M_2)=4`. Thus a strict gap exists iff `max_φ φ(M_2)>4`,
i.e. iff `R~(M_2)=2^ω>4`, iff `ω>2` (strict monotonicity of `2^x`). For (2),
committed `round17_realize` Theorem 2 constructs a GP1–GP7 finite-metric
price from any 3-party spectral point and Theorem 3 shows any GP1–GP7 price
on a nondegenerate 3-point space arises from a full-set spectral point;
hence a GP1–GP7 separator exists iff some spectral point separates. ∎

*Conditional dependencies (explicit).* `Q~(M_2)=4` (VC17 Theorem 1 /
CVZ_GRAPH Theorem 1.1.37); `R~(M_2)=2^ω` (CVZ_GRAPH Def. 1.1.22 / Prop.
1.1.16); spectral duality (CVZ Proposition 1.6); interval form (VZ26 Theorem
1.1, unrefereed 2026 preprint); GP1–GP7 realization (committed sibling text
`round17_realize` Theorems 2–3, 3-party only). **No proof of `ω>2` is claimed.**

*GP8 / perimeter.* For the uniform singleton quantum functional
`θ=(1/3,1/3,1/3)`, `F^θ(iota_{ab}Δ_{ab}(2))=2^{θ_a+θ_b}=2^{2/3}`, so
`e_{ab}=log_2 F=2/3` and `e_{01}+e_{02}+e_{12}=2` exactly
(`results.json: decoupling.gp8_perimeter`). This functional takes value `4`
on both `Δ_4` and `M_2` (see Theorem 9/class K), so it does not separate; any
GP8 separator would still imply `ω>2`, while existence of a separating
spectral point satisfying the perimeter identity is open.

---

## 7. Theorem 7 — resource-model decoupling and non-multiplicativity

**Theorem 7.** (a) Single-copy invariants separate `Δ_4` and `M_2`
unconditionally:
`Q(Δ_4)=4>2=Q(M_2)`, `R(Δ_4)=4<7=R(M_2)`,
border rank `4<7=border rank(M_2)`.
(b) The rectangular factorization
`M_2 = 〈2,1,1〉⊗〈1,2,1〉⊗〈1,1,2〉` holds exactly (party-2 bit swap). Each
factor has a 1-dimensional leg, hence `Q=Q~=1` and `R=R~=2`. Consequently

```
Q(M_2)=2 > 1 = 1·1·1         (Q fails multiplicativity)
Q~(M_2)=4 > 1 = 1·1·1        (Q~ fails multiplicativity)
R(M_2)=7 < 8 = 2·2·2         (R fails multiplicativity)
R~(M_2)=2^ω < 8 = 2·2·2      (R~ fails multiplicativity, using ω<3)
```

*Proof.* (a) exact values from Theorems 3–4 and profile/support of `Δ_4`.
(b) Direct support check `core.rectangular_factorization`; factor local dims
are `(2,1,2),(2,2,1),(1,2,2)` with singleton-leg flattening rank `1`, so no
`<2>_3` restriction of a factor exists (`Q=Q~=1`); support 2 and max
flattening rank 2 give `R=R~=2` (gauge lower 2, support upper 2). Product
dims `(4,4,4)`, support 8, equal to `M_2` after bit-swapping party 2. Values
on `M_2` from Theorems 3–5 and the cited `ω<3` bracket. ∎

*Interpretation.* The equivalence of Theorem 6 is specific to the
**multiplicative** spectral/GP1–GP7 model. Relaxing multiplicativity (using
single-copy quantities) decouples the separation from `ω>2`; `Q`, `Q~`, `R`
and `R~` are exactly the natural normalised monotones that fail this axiom
(CVZ Remark 1.7 records the same non-multiplicativity phenomenon).

*Certificates.* `results.json: decoupling.single_copy_separators`,
`m2_bounds.M2_rectangular_factorization`,
`m2_bounds.M2_non_multiplicativity`.

---

## 8. Theorem 8 — party count and admissible geometry do not decouple

**Theorem 8.** (a) `M_2⊗〈1〉` and `Δ_4⊗〈1〉` are 4-party tensors of local
dimensions `(4,4,4,1)` and supports `8` and `4`, with identical complete
labeled bipartite profiles `[4,4,4,1,4,4,4]`; every cut is flat
(`G^2=λG` exact), so normalized bipartite spectra coincide. Padding by the
1-dimensional unit tensor preserves every spectral-point value
(`φ(T⊗〈1〉)=φ(T)`); hence `Δ(M_2⊗〈1〉)=[4,2^ω]`,
`Δ(Δ_4⊗〈1〉)=[4,4]`, and separation still holds iff `ω>2`. The same holds
after iterated `<1>` padding to any party count `k≥3`.
(b) Any GP1–GP7 finite-metric price on a 3-point pseudometric space is
determined by a 3-party spectral point (committed `round17_realize`
Theorems 2–3); changing the pseudometric (tripod/scaled/non-Euclidean) does
not decouple the `Δ_4/M_2` separation from `ω>2`. Moreover the uniform
singleton quantum functional satisfies the GP8 perimeter identity `=2` but is
blind (value `4` on both), so GP8 does not provide a known separating point.

*Proof.* (a) direct exact profile and flatness computation
(`core.pad_unit_one`, `core.profile_report`); `1` is the unit tensor
`〈1〉_1`, so `φ(T⊗〈1〉)=φ(T)φ(〈1〉)=φ(T)`. (b) as in Theorem 6/GP8. ∎

*Certificates.* `results.json: decoupling.party_padding`,
`decoupling.gp8_perimeter`, `decoupling.class_k_blindness`.

---

## 9. Theorem 9 — `k=4` open route, class K blindness, graph tensors, unmatched separators

**Theorem 9.** (a) **Class K blindness.** On `Δ_4` and `M_2`, all gauge
points equal `4` (profiles `[4,4,4]`, all cuts flat, `log2` exponents
`[2,2,2]`, uniform average `2`) and every singleton quantum functional
equals `4`; no separator exists in the gauge-plus-singleton-quantum class K.
(b) **`k=4` matched pairs.** Exact profiles: `OA_+` and `OA_-` are
`[4,16,16,4,16,4,4]` all flat; `T_trivial` and `T_pauli` are
`[4,4,16,4,16,4,4]` all flat. All four have `R~=16` exactly (max cut rank
`16` = support `16`); their `Q~` intervals are `[3,4]` (OA) and
`[√5,4]` (twisted, with conditional committed sharpening
`[(729/16)^{1/3},4]` under the Kleinberg premiss). No separator is known on
either pair and no implication to/from `ω>2` is established: this is a genuine
open decoupling route.
(c) **Small `K_4/D_4/Q_8` bounds.** Own exact profiles: `T_2(C_4)=K_4`
gives `[4,4,16,4,4,4,4]` all flat, support 16; `D_4` and `Q_8` group tensors
(associated, identity, inverses verified exactly) give
`[8,8,20,8,8,8,8]`, support 512, with mask 5 non-flat (`G^2≠λG` exact).
Cited endpoints (committed `round17_k4_subrank` text): `Δ(K_4)=[4,16]`,
`Δ(D_4)=Δ(Q_8)=[8,20]`, `Q(D_4)=Q(Q_8)∈{6,7}`, `Q(K_4)=2`.
(d) **Graph tensors.** For six graphs `rank_S(T_2(G))=2^{#cut edges}` on
every canonical cut; `Q~(T_2(G))=2^{mincut(G)}` (CVZ_GRAPH Theorem 1.1.37).
For bipartite `G`, `R~=2^{maxcut(G)}` exactly: `C_4` gives `[4,16]`,
`P_4` and `K_{1,3}` give `Q~=2,R~=8`. For `C_3` (=`M_2`),
`R~=2^ω`, so strictness beyond the max-cut gauge `4` is exactly `ω>2`. For
non-bipartite `C_5`, `Q~=4` and `16≤R~≤32`; for the complete graph `K_4`,
`Q~=8` and `16≤R~≤64`; strictness is open and CVZ_GRAPH Question 1.3.2
(`ω(T(G))=f(G)` for every `G`) is known only for bipartite `G`, specializing
at `C_3` to `ω=2`; no equivalence to `ω>2` is known for `C_5` or complete
`K_4`.
(e) **Unmatched unconditional separators.** `Δ(Y_3)=[3,3]` and
`Δ(M_2)=[4,2^ω]` are disjoint (`3<4`); `Δ(W_3)=[3/2^{2/3},2]` (CVZ_GRAPH
Theorem 1.1.34 gives `Q~(W_3)=2^{h(1/3)}=3/2^{2/3}` via local bit flip to
`D_{(1,2)}`; `R~(W_3)=2` from border rank 2 and gauge lower 2, committed
round17_cw) and `[3/2^{2/3},2]` is disjoint from `[4,2^ω]` since
`(3/2^{2/3})^3=27/4<8=2^3` and `2<4`. Every spectral point separates these
pairs without `ω`, but they are not matched complete-bipartite-spectrum pairs.
(f) **`Y_3/U_3`.** Both have profile `[3,3,3]` flat; single-copy
`Q(Y_3)=3>2=Q(U_3)` and `R(Y_3)=3<4=R(U_3)` separate unconditionally, while
a spectral/GP1–GP7 separator exists iff `R~(U_3)>3`, open with
`3≤R~(U_3)<3931/1000` (committed round17_cw; Alman–Li arXiv:2605.21738v2
abstract).

*Proof.* Exact profiles/flatness/box computations in `core` and `sections`;
cited endpoints and bounds as listed. ∎

---

## 10. Honest negatives, open ledger, and residual risks

**Honest negatives.**

1. No proof of `ω>2` is given; no claim of `ω>2`; the omega upper bound is
   used only to certify `2^ω<8<16`.
2. No unconditional universal spectral-point or GP1–GP7 price separator for
   any matched complete-bipartite-spectrum pair is constructed.
3. Class K (gauge points + singleton quantum functionals) is blind on
   `Δ_4/M_2`; any separator must be outside K (and existence is equivalent to
   `ω>2` for this pair).
4. Changing party count by `<1>` padding does not decouple; changing geometry
   inside GP1–GP7 does not decouple; GP8 is open.
5. Single-copy `Q`, `R`, border rank separate `Δ_4/M_2` but are not spectral
   points (non-multiplicativity certified).
6. Unmatched pairs `Y_3/M_2` and `W_3/M_2` separate without `ω` but are not
   information-invisible.
7. The `k=4` matched pairs and non-bipartite graph-tensor strictness are open;
   no separation and no `ω` implication is claimed.
8. The 2026 preprint indexed as arXiv:2612.04515 / aiXiv:2612.07631 could not
   be fetched (DNS failure for `hexagonmath.org`); search-index AI summaries
   conflicted on `Q(M_2)` (one claimed `3`). Our proof of `Q(M_2)=2` is
   self-contained; no priority is claimed.
9. `VZ26`, `ALMAN_LI26` and a 2026 omega-improvement preprint are unrefereed;
   the original Alder–Strassen 1981 text was not fetched (the lower bound used
   is the fetched Landsberg Theorem 4.1).
10. The `D_4/Q_8` Wedderburn identity and endpoints, `OA±` boxes, `U_3`
    exact rank/subrank, and `T_rect` degenerations are committed sibling text
    (read only as text, never imported); this lane independently recomputes
    profiles, group axioms, mask-5 non-flatness, graph cut ranks and `M_2`
    invariants.

**Open problems.** (1) `ω>2` (equivalently a GP1–GP7 spectral separator for
`Δ_4/M_2`); (2) `R~(U_3)>3`; (3) exact `Q~` on the `k=4` matched pairs and
whether any `k=4` separation is decoupled from `ω>2`; (4) strictness
`ω(T(G))>maxcut(G)` for non-bipartite graphs (`C_5`, complete `K_4`); exact
`R~` ranges `[16,32]` and `[16,64]`; (5) existence of a separating spectral
point for `Δ_4/M_2` with the GP8 perimeter identity; (6) exact `Q(M_n)` for
`n≥3` and the exact-vs-border subrank gap.

**Residual risks.** The main exact rank lower bound and the asymptotic
endpoints of `M_2` are external cited theorems; the `Q(M_2)=2` proof is
self-contained but its novelty relative to the inaccessible 2026 preprint is
unknown; `ω>2` remains open; GP1–GP7 equivalence is only established for
3-party tensors in the committed sibling lane.

---

## 11. Sources with exact versions, URLs, theorem numbers

1. **V. Strassen**, *Gaussian elimination is not optimal*, Numer. Math. 13
   (1969) 354–356, DOI 10.1007/BF02165411,
   <https://doi.org/10.1007/BF02165411>. Used: 7-term decomposition of `M_2`
   (rebuilt and verified coefficient-wise in `core.strassen_identity`).
2. **J. M. Landsberg**, *The border rank of the multiplication of two by two
   matrices is seven*, arXiv:math/0407224v3 (5 Apr 2006),
   <https://arxiv.org/abs/math/0407224v3>; J. Amer. Math. Soc. 19 (2006)
   no. 2, 447–459. Used: title theorem (`M_Mult ∉ σ_6(Seg(P^3×P^3×P^3))`,
   border rank 7); **Theorem 4.1** (`rank(M_A) ≥ 2 dim A − 1` for a simple
   `k`-algebra `A`, proof reproduced in the paper; gives `R(M_2)≥7`).
   Fetched PDF response `my0s4cka0nrfm8`.
3. **A. Alder, V. Strassen**, *On the algorithmic complexity of associative
   algebras*, Theoret. Comput. Sci. 15 (1981) 201–211,
   <https://www.sciencedirect.com/science/article/pii/0304397581900700>.
   Used: original algebraic lower bound `L(A)≥2 dim A − t(A)`; full text not
   fetched, quoted via search index and Landsberg Theorem 4.1. Caveat recorded.
4. **S. Kopparty, G. Moshkovitz, J. Zuiddam**, *Geometric Rank of Tensors and
   Subrank of Matrix Multiplication*, LIPIcs vol. 169, CCC 2020, 35:1–35:21,
   DOI 10.4230/LIPIcs.CCC.2020.35, arXiv:2002.09472,
   <https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.CCC.2020.35>.
   Used: **Theorem 1** (`Q(T)≤GR(T)≤SR(T)`), **Theorem 2**
   (`Q̄(T)≤GR(T)`), **Theorem 3**
   (`Q̄(〈m,m,m〉)=GR(〈m,m,m〉)=⌈3m²/4⌉`; at `m=2`, `Q̄(M_2)=3`).
   Fetched PDF response `my0rvxnqdouyoy`.
5. **M. Christandl, P. Vrana, J. Zuiddam**, *Asymptotic tensor rank of graph
   tensors: beyond matrix multiplication*, arXiv:1609.07476v2 (10 Sep 2019),
   J. comput. complex. 28 (2019) 57–111, DOI 10.1007/s00037-018-0172-8,
   <https://arxiv.org/abs/1609.07476>. Used: **Definition 1.1.1** (`T_n(G)`);
   **Example 1.1.2** (`T_n(C_3)=〈n,n,n〉` is the matrix multiplication tensor, `T_n(C_5)`);
   **Example 1.1.21/Eq. (4)** (`Q(T(G))≤2^{g(G)}≤2^{f(G)}≤R(T(G))` and
   `q≤g≤f≤ω`); **Definition 1.1.22** (`ω=ω(T(C_3))`); **Theorem 1.1.34**
   (`q(D_{(1,k-1)})=q_M(D_{(1,k-1)})=h(1/k)`); **Theorem 1.1.37** (VC17:
   `q_M(T(G))=q(T(G))=g(G)`); **Question 1.3.2** (max-cut equality known only
   for bipartite graphs; `C_3` specializes to `ω=2`). Fetched PDF response
   `my0s4nnv40zfvi`.
6. **P. Vrana, M. Christandl**, *Entanglement distillation from
   Greenberger–Horne–Zeilinger shares*, arXiv:1603.03964v2 (30 Mar 2016),
   Commun. Math. Phys. 352(2) (2017) 621–627, DOI 10.1007/s00220-017-2861-6,
   <https://arxiv.org/abs/1603.03964>. Used: **Theorem 1** (asymptotic SLOCC
   rate = minimum hypergraph cut; restated as CVZ_GRAPH Theorem 1.1.37).
   Fetched abstract response `my0s4ma6b4kw1t`.
7. **M. Christandl, P. Vrana, J. Zuiddam**, *Universal points in the
   asymptotic spectrum of tensors*, arXiv:1709.07851v3 (26 May 2018),
   J. Amer. Math. Soc. 36(1) (2023) 31–79, DOI 10.1090/jams/996,
   <https://arxiv.org/abs/1709.07851>. Used: **Theorem 1.1** (spectral
   theorem); **Remark 1.2** (degeneration); **Example 1.4** (gauge points);
   **Proposition 1.6** (`Q~=min_φ φ`, `R~=max_φ φ`); **Remark 1.7** (`Q~`,
   `R~` not multiplicative); **Theorem 3.30** and **Corollary 3.31**
   (singleton quantum functionals are universal spectral points). Fetched PDF
   response `my0s535ms2e69h`.
8. **P. Vrana, J. Zuiddam**, *The asymptotic spectrum of tensors is
   connected*, arXiv:2611.34664v1 (25 Nov 2026),
   <https://arxiv.org/abs/2611.34664>. Used: **Theorem 1.1 / abstract**
   (`Δ(T)` is a closed interval `[Q~(T),R~(T)]`). Unrefereed 2026 preprint;
   fetched abstract response `my0s4m3uvna8l1`.
9. **V. Strassen**, *The asymptotic spectrum of tensors*, J. Reine Angew.
   Math. 384 (1988) 102–152, DOI 10.1515/crll.1988.384.102. Used: Theorem 3.8,
   Eq. (3.10), quoted through CVZ.
10. **V. Strassen**, *Degeneration and complexity of bilinear maps: some
    asymptotic spectra*, J. Reine Angew. Math. 413 (1991) 127–180, DOI
    10.1515/crll.1991.413.127. Used: tight-tensor support-functional formula,
    quoted through CVZ_GRAPH.
11. **V. Vassilevska Williams, Y. Xu, Z. Xu, R. Zhou**, *New Bounds for Matrix
    Multiplication: from Alpha to Omega*, arXiv:2307.07970v2 (4 Nov 2023),
    SODA 2024, DOI 10.1137/1.9781611977912.134,
    <https://arxiv.org/abs/2307.07970>. Used: abstract `ω ≤ 2.371552`,
    `α ≥ 0.321334`. Fetched abstract response `my0s4bl3dmiehg`.
12. **Alman–Li** (arXiv listing author B. Li; committed sibling text cites
    J. Alman and B. Li), *Asymptotic Rank Speedup Theorems, Revisited*,
    arXiv:2605.21738v2 (23 Sep 2026),
    <https://arxiv.org/abs/2605.21738>. Used: abstract (1) asymptotic rank of
    `cw_2` is `<3.931`. Unrefereed 2026 preprint; fetched abstract response
    `my0s51mfl1kwnd`.
13. **Committed Round-17 sibling texts used as data only (no imports):**
    `round17_k4_subrank/notes.md` (`K_4` profile, `Q~=4`, `R~=16`, `D_4/Q_8`
    endpoints `[8,20]`, `Q(D_4)=Q(Q_8)∈{6,7}`, `Q(K_4)=2`, twisted single-copy
    intervals); `round17_balcon/notes.md` (master table, `Q~` intervals, class
    K); `round17_realize/notes.md` (Theorems 2–3 GP1–GP7 realization,
    `Δ_4/M_2` iff `ω>2`, GP8 perimeter); `round17_endpoint_exact/notes.md`
    (Wedderburn, OA boxes, rectangle degenerations); `round17_cw/notes.md`
    (`U_3` rank/subrank/asymptotic intervals, `W_3` data).

**Source caveats.** Search-index AI summaries conflicted on `Q(M_2)` (one
claimed exact `3`, another `2`). KMZ20 proves only `Q(M_2)≤3` and
`Q̄(M_2)=3`; our self-contained proof gives `Q(M_2)=2`. A 2026 preprint
indexed as arXiv:2612.04515 / aiXiv:2612.07631 (*A quadratic bound for the
exact subrank of matrix multiplication*) could not be fetched (`hexagonmath.org`
DNS failure); no reliance is placed on it. 2026 preprints `VZ26`, `ALMAN_LI26`
and a 2026 omega-improvement preprint are unrefereed. The Alder–Strassen 1981
full text was not fetched.

**Bounded novelty comparison (no priority overclaim).** The spectral duality,
graph-tensor min-cut theorem, gauge/quantum functionals, tight-tensor theory,
KMZ20 geometric-rank bound and the rank/border-rank of `M_2` are all in the
audited literature. This lane contributes: (i) an exact self-contained proof
that `Q(M_2)=2` (hence `Q(M_2)=2<3=Q̄(M_2)`), with the slice block/rank
structure and the rectangular non-multiplicativity certificate; (ii) the
resource-model decoupling theorem (single-copy `Q/R/border-rank` separate
`Δ_4/M_2` unconditionally while the multiplicative/spectral model is
equivalent to `ω>2`); (iii) systematic no-decouple checks for party padding
and finite-metric geometry, plus the open `k=4` and non-bipartite graph-tensor
decoupling ledgers; (iv) exact graph-tensor, `D_4/Q_8`, `OA±`, twisted and
padded-profile certificates.

---

## 12. Deterministic reproduction and test coverage

`python3 -m experiments.round18_mm_connection.run_all` writes
`data/results.json` (canonical sorted JSON; strings/ints/bools only) and
`manifest.json` (SHA-256 of `results.json` and all six owned source paths plus
`tests/test_round18_mm_connection.py`). `tests/test_round18_mm_connection.py`
checks: schema/prefix/owner/round, manifest hashes against committed files,
deterministic rebuild equality, claims ledger schema/statuses, absence of
floats/RNG/clock/sibling imports and `Fraction(` text in results, all declared
checks passing, and independent recomputation of the `M_2/C_3/K_4/C_4/M_4`
identities, slice block/rank lemmas, Strassen 7-term, rectangular factorization,
box and exhaustive monomial search, graph cut-rank catalogue, `D_4/Q_8`
profiles and mask-5 non-flatness, padded profiles, omega rational certificates,
class-K blindness, single-copy separators, spectral equivalence and open
ledger fields. Bounded exact computations are finite certificates only and
never promote a finite check to an asymptotic theorem.
