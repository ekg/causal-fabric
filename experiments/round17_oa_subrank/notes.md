# Round-17 Wave-8 lane `round17_oa_subrank`

Owner: `round17-oa-subrank` · round 17 · claim prefix `R17OASUB-` ·
directory `experiments/round17_oa_subrank/` · test file
`tests/test_round17_oa_subrank.py`.

Commands:

```bash
python3 -m experiments.round17_oa_subrank.run_all
python3 -m pytest -q tests/test_round17_oa_subrank.py
python3 tools/verify_manifests.py
```

All central arithmetic is exact: Python integers, `fractions.Fraction`,
GF(2) ranks and GF(4) support arithmetic (`a = a0 + a1*omega`,
`omega^2 = omega + 1`, addition = xor, elements encoded `0..3`); the
Hadamard/Fourier matrices are unnormalised integer (+-1) matrices. There is no
floating point, no randomness, no wall clock and no sibling-lane import in
`core.py`, `sections.py`, `run_all.py`, `data/results.json` or `manifest.json`.
Bounded finite searches have declared node caps and certify finite statements
only; no bounded computation is promoted to an unbounded or asymptotic claim.

**Startup web-search verification.** `web_search` and `fetch_content` were
executed before any lane file was edited. Search response ids:
`my0jauwnp8mso3`, `my0jassh163rcn`, `my0jav6sg73xhw`, `my0jew9dwdd2p6`,
`my0jexqyu8le6g`, `my0jld94wtcn9e`, `my0jh85vivjti4`. Fetch response ids:
`my0jauwnx5sor3`, `my0jasshp6w39c`, `my0jav6s5hybus`, `my0jbia3aalfir`,
`my0jbo5zlkc6lm`, `my0jew9d8efb97`, `my0jexqyovydbm`, `my0jld94e0rvvo`,
`my0jgwtom1424p`, `my0jo28wnnhuvo`, `my0jryovew767q`, `my0jryionet8q3`,
`my0jryfjfphwmz`, `my0jryugi7e6ii`, `my0jryxsejnbd2`,
`my0js0jjxyzlmb`, `my0js0g4gqouit`. Exact versions, URLs and theorem numbers
are in Section 9.

Status labels: **proved** (symbolic proof here plus exact certificates),
**independently reproduced** (named external theorem with exact version /
theorem number and exact finite certificate), **conjectural/open**,
**refuted** (used once for a secondary claim). No priority over
Strassen/VC17/CVZ/VZ26/CGS23/ALP26/BCFLN26/Winograd/Shitov/Flanders is
claimed.

---

## 0. Short verdict

This lane attacks the Wave-7 open endpoints `Q~(OA±)`, `Q~(twisted)` and
`R~(T1_m)` and tests the listed structural mechanisms (slice/partition/analytic
rank, tensor powers and boxes, coding/orthogonal-array structure,
graph/hypergraph/group/algebra identifications, degeneration/polystability,
known spectral theorems). It proves:

1. **The twisted lower bound strictly improves `sqrt(5)` to `sqrt(6)`.** An
   exact monomial box `<6>_4 <= T_trivial^{⊗2}` and
   `<6>_4 <= T_pauli^{⊗2}` is certified (subsets in the 16-label tensor-square
   basis; six matching terms with coefficients ±1, rescaled exactly). Hence
   `Q~(T_trivial), Q~(T_pauli) ∈ [sqrt(6), 4]`, with exact brackets
   `144/25 < 6 < 25/4` and `6 > 5`.
2. **Exact n=2 monomial box maxima.** Exhaustive bounded exact searches prove
   `Q_M(T_trivial^{⊗2}) = Q_M(T_pauli^{⊗2}) = 6` (no box of size 7) and
   `Q_M(OA_plus^{⊗2}) = Q_M(OA_minus^{⊗2}) = 9` (no box of size 10). The OA
   box maximum 9 is exactly the Cartesian product of the single-copy `<3>_4`
   box; the monomial-box method cannot improve `Q~(OA±) >= 3`. For
   `T(G_m)` at `m=1,2,3,4` the maxima are `1,2,2,6`.
3. **Structural identifications.**
   - `T_trivial^{⊗n} = T(G_n)` for `G_n=(F_2^2)^n`, with support
     `{(A,B,A^B,A^B)}`. `T(G_1)` (dims `2^4`) is locally invertible over `Q`
     equivalent to the 4-qubit path graph state `P4`: exact unnormalised
     Hadamard on qubits 1,3 maps `P4` to `4·T(G_1)`. Thus
     `Q~(T_trivial) = Q~(P4)^2 = Q~(T(G_1))^2`.
   - `T1_m = T_2(G_m)` exactly, the 2-colour graph tensor of a triangle with
     `m` pendant edges at `A` (independent edge-variable construction for
     `m=1,2,3`; exact profile `[8,8,8,2,4,4,4]` for `m=1` equal to
     `2^{# crossing edges}`). `maxcut(G_m)=m+2`, `mincut(G_m)=1`.
     Consequently `Q~(T1_m)=2` exact and
     `R~(T1_m) ∈ [4·2^m, 2^{ω+m}]` (also `≤ 7·2^m`), with equality
     `R~(T1_m)=4·2^m` if `ω=2` (CVZ Question 1.3.2 class); an endpoint
     difference implies `ω>2`, while the converse is open.
4. **Exact Fourier/party-permutation structure.** `H_4^{⊗4}` maps `OA_plus` to
   16 times the `(C,D,A,B)`-permuted `OA_plus` (self-dual), `OA_minus` to a
   full-support 256-entry tensor with coefficients `14` on 16 dual points and
   `-2` on 240 points, `T_trivial` to 16 times the same permuted `T_trivial`,
   and `T_pauli` to a support-64 tensor of coefficients `±8` (not support 16). The Fourier supports of the matched phase pairs
   therefore differ exactly (`16 vs 256`; `16 vs 64`).
5. **Graph/hypergraph and F2-linear quotient obstructions.** Exact enumeration
   of all 4-vertex hypergraphs with edge alphabet sizes in `{2,4}`, local
   dimensions `(4,4,4,4)` and support 16 yields 46 cut profiles; neither OA
   `[4,16,16,4,16,4,4]` nor twisted `[4,4,16,4,16,4,4]` occurs, so neither is
   locally GL-equivalent to such a graph/hypergraph tensor. For
   coordinatewise F2-linear local quotients: in `OA^{⊗n}` every pair of party
   variables `(I,J,I+J,I+ωJ)` is jointly surjective over F2 (exact ranks 4,8
   for n=1,2), so no nonzero scalar F2-linear functional can be shared across
   two distinct parties; in twisted^{⊗n} only `C,D` share `I+J` (the other
   pairs have full rank). Thus no coordinatewise F2-linear quotient of
   `OA^{⊗n}` or twisted^{⊗n} can produce a connected graph/hypergraph tensor
   with a non-isolated shared scalar variable. Scope: coordinatewise F2-linear
   maps only; arbitrary complex-linear maps are not covered.
6. **Obstruction audit of the listed methods.** All four tensors are balanced
   (singleton Gram `4·I_4`, norm² 16), hence polystable and without strict
   balanced local-GL degenerations; standard-basis tightness systems have rank
   13 (OA±, dim 3, all party projections constant) and rank 10 (twisted, dim 6,
   parties A,B constant); singleton quantum functionals, gauge points, support
   functionals and asymptotic slice rank all have value 4 on these balanced
   dims-4 tensors; laminar upper quantum functionals are spectral with value
   `∏ r_b^{θ_b} >= 4`. Hence none of these methods can prove `Q~ < 4` or
   separate the matched phase pairs.
7. **Honest negatives.** No exact `Q~(OA±)` inside `[3,4]`; no exact
   `Q~(T_trivial/T_pauli)` inside `[sqrt(6),4]`; no proof of
   `R~(T1_m)>4·2^m`; no endpoint separation, no unconditional universal
   spectral-point or GP1–GP7 separator. A secondary auto-generated web answer
   claiming `Q~(OA)=4` from a "4-term diagonal restriction" is **refuted** by
   `Q(OA±)=3` exactly.

---

## 1. Definitions, fields, caps

- `k`-tensor `T ∈ V_1 ⊗ ... ⊗ V_k`; restriction `S <= T` iff
  `S = (A_1⊗...⊗A_k)T`; `<r>_k = Σ_{j=1}^r e_j^{⊗k}`; `Q, R, Q~, R~` as
  in CVZ (arXiv:1709.07851v3) and CGS (arXiv:2212.01668v2).
- `Q_M(T)` is the largest `r` with a coordinate (monomial) box restriction
  `<r>_k <= T`; tensor powers label party values by `a*4+b` for the pair of
  two copies, so `F_2^4` addition is bitwise xor on the four-bit label.
- Universal spectral points `φ` are restriction-monotone, multiplicative,
  additive and normalized `φ(<r>_k)=r`; `Q~=min_φ φ`, `R~=max_φ φ`
  (CVZ Prop. 1.6; STR88 Thm 3.8); `Delta(T)=[Q~,R~]` is a closed interval
  (VZ26 Thm 1.1). Gauge (flattening-rank) points are spectral (CVZ Ex. 1.4 /
  STR88 Eq. 3.10); singleton quantum functionals are spectral (CVZ Thm 3.30 /
  Cor. 3.31); asymptotic slice rank equals the minimum over singleton quantum
  functionals (CVZ Cor. 5.7); laminar upper quantum functionals are spectral
  (VZ26 Thm 1.9/6.8).
- Balanced: singleton Gram matrices scalar multiples of identity; flat cut
  marginal: nonzero normalized eigenvalues all `1/rank`.
- Fields: exact certificates over `Q`, `GF(2)` and `GF(4)`; spectral and
  asymptotic statements over `C` via cited theorems.
- Caps (`results.json.parameters.caps`): 4 four-party catalog tensors, 4
  tensor squares, 8 box certificates, 9 box-search instances with node cap
  `10^6` (`N=16` twisted and OA searches both terminate below cap), 46
  hypergraph profiles, 4 tightness systems, 4 balanced checks, 4 party-variable
  instances, `m ∈ {1,2,3}` for the graph family. All bounded computations
  certify finite identities/ranks/orderings only.

---

## 2. Tensor powers, monomial boxes and the `sqrt(6)` improvement

### 2.1 Group-tensor form and cluster-state square root

Define `T(G_m) = Σ_{a,b∈F_2^m} |a,b,a+b,a+b>` with local dimension `N=2^m`
and addition xor. The tensor product `T_trivial^{⊗n}` has local labels
`(a_1,...,a_n)` and support
`{(A,B,A+B,A+B) : A,B ∈ F_2^{2n}}` because addition in `(F_4)^n` is
componentwise xor and the label encoding splits the bits. This is exactly
`T(G_{2n})`. For `n=1`, `T(G_1)` has dims `(2,2,2,2)` and profile
`[2,2,4,2,4,2,2]`.

**Exact cluster identification.** Let `P4` be the unnormalised 4-qubit path
graph state on `0-1-2-3`:
`P4 = Σ_{x∈{0,1}^4} (-1)^{x_0x_1+x_1x_2+x_2x_3}|x>`.
Let `H=[[1,1],[1,-1]]` and apply `H` on qubits 1 and 3. Exact integer
multiplication gives `(H_1⊗I_2? actually H on qubits 1,3) P4 = 4·T(G_1)`,
checked entrywise in `core.cluster_equivalence_certificate` (all 16 support
entries, support size 4, coefficient `4`). Hence `T(G_1)` is locally GL-/
Hadamard-equivalent over `Q` to the 4-qubit linear cluster state, and
`Q~(T_trivial) = Q~(T(G_2)) = Q~(T(G_1)^{⊗2}) = Q~(T(G_1))^2`.

### 2.2 Exact box r=6 in the twisted square

In the tensor-square 16-label basis, let

```
A = [0, 1, 2, 4, 8, 15]
B = [0, 6, 9, 12, 13, 14]
C = D = [0, 3, 5, 7, 10, 11]
```

The support terms inside `A×B×C×D` are exactly the six diagonal-matching
terms

```
(0,0,0,0), (1,6,7,7), (2,9,11,11), (4,14,10,10), (8,13,5,5), (15,12,3,3)
```

with projections of size 6 on every leg. Coefficients are all `+1` for
`T_trivial^{⊗2}` and `(+1,+1,-1,+1,-1,-1)` for `T_pauli^{⊗2}`; scaling the
last-leg basis vector for each matched value by the reciprocal coefficient
gives `<6>_4` exactly. Therefore

```
Q(T_trivial^{⊗2}) >= 6,   Q(T_pauli^{⊗2}) >= 6,
Q~(T_trivial), Q~(T_pauli) ∈ [sqrt(6), 4].
```

Exact integer brackets: `(12/5)^2 = 144/25 < 6 < 25/4 = (5/2)^2`, and
`6 > 5`, so the new lower bound is strictly above the committed `sqrt(5)`.
The upper bound `4` is the singleton cut rank / singleton quantum-functional
value (unchanged).

### 2.3 Exhaustive n=2 monomial maxima (bounded exact search)

`core.search_group_tensor_box(N,r,cap)` enumerates all matched pairs with
symmetry reduction: simultaneous translation of `A,B` preserves `a+b` up to
the same `2g=0`; for `r>=2` we may move one matched `a`-value to `0` and
apply `GL(m,2)` to map another matched `a`-value to `1`, so WLOG `0,1∈A`.
Pairs are ordered by increasing `a`, and all `b`-values are enumerated. It
checks that no off-diagonal sum lies in the chosen sum set. Exact results:

| instance | `N` | `r` | solutions | nodes | cap hit | exhaustive |
|---|---|---|---|---|---|---|
| `T(G_1)` | 2 | 2 | 0 | 3 | no | yes => max 1 |
| `T(G_2)` | 4 | 2 | 8 | 13 | no | yes |
| `T(G_2)` | 4 | 3 | 0 | 13 | no | yes => max 2 |
| `T(G_3)` | 8 | 2 | 48 | 57 | no | yes |
| `T(G_3)` | 8 | 3 | 0 | 57 | no | yes => max 2 |
| `T(G_4)` | 16 | 6 | 10752 | 247537 | no | yes |
| `T(G_4)` | 16 | 7 | 0 | 247537 | no | yes => max 6 |

Thus `Q_M(T_trivial^{⊗2}) = Q_M(T_pauli^{⊗2}) = 6` exactly, and no n=2
monomial box improves beyond 6. For `T(G_m)` at `m=1,2,3,4` the monomial box
maxima are `1,2,2,6` (non-monotone in `m`, consistent with the n=2 box
beating the product `2·2=4`).

`core.search_oa_square_box(r,cap)` uses the F4-linear symmetry of the OA code
`{(I,J,I+J,I+ωJ)}`: codeword translation moves one matched term to
`(0,0,0,0)`, and `GL(2,F_4)` acting locally on all four parties moves a
second matched term's `I`-value to `1`; remaining matched `I`-values lie in
`{2,...,15}` and are taken in increasing order. Exact results:

| instance | `r` | solutions | nodes | cap hit | exhaustive |
|---|---|---|---|---|---|
| `OA_plus^{⊗2}` | 9 | 3072 | 106695 | no | yes |
| `OA_plus^{⊗2}` | 10 | 0 | 819722 | no | yes => max 9 |

By subset monotonicity (deleting matched pairs preserves the box property),
no box of size `>10` exists either. Hence
`Q_M(OA_plus^{⊗2}) = Q_M(OA_minus^{⊗2}) = 9`, attained by the Cartesian
product of the single-copy `<3>_4` box; the monomial method gives no
improvement over `Q~(OA±) >= 3`.

---

## 3. Structural identification, Fourier duality and graph/hypergraph tests

### 3.1 `T1_m = T_2(G_m)` and graph-tensor consequences

For every `m>=1`, `T1_m` (dims `(4·2^m,4,4,2,...,2)`, support
`(2i+j)·2^m+q, 2j+k, 2k+i, bits(q)`) is the 2-colour graph tensor
`T_2(G_m)` of the graph `G_m` with vertices `A,B,C,D_1,...,D_m` and edges
`AB,BC,CA` (triangle) plus `AD_r` (m pendants). The local bit orderings are:
`A: (i,j,q_1,...,q_m)`, `B:(j,k)`, `C:(k,i)`, `D_r:q_r` (edge variables
`i` on `CA`, `j` on `AB`, `k` on `BC`, `q_r` on `AD_r`). Exact support
equality with an independent edge-variable construction is certified for
`m=1,2,3`. For a 2-colour graph tensor the flattening rank across a vertex
cut `S|S^c` is `2^{|δ(S)|}` (rows are indexed by crossing-edge colours and
internal left colours are repeated; columns by crossing-edge colours and
internal right colours), so for `m=1` the exact profile is
`[8,8,8,2,4,4,4]`, matching `2^{|δ(S)|}` on all seven canonical masks.

`G_m` has `mincut g(G_m)=1` (isolate a pendant vertex) and
`maxcut f(G_m)=m+2`: the cut `S={A}` cuts the two triangle edges `AB,AC` and
all `m` pendant edges, while a triangle cannot have all three edges cut and
each pendant contributes at most one (upper bound `2+m`). Therefore:
- `Q~(T1_m)=2^{g(G_m)}=2` (VC17 Thm 1 / CVZ Thm 1.1.37);
- `R~(T1_m) >= 2^{f(G_m)}=4·2^m` (CVZ Example 1.1.21, Eq. (4));
- `T1_m = (iota_{ABC} M_2) ⊗ Bell_1 ⊗ ... ⊗ Bell_m` in the `n=m+3` party
  semiring, so `R~(T1_m) <= 2^{ω+m}` (submultiplicativity; `R~(Bell)=2`,
  `R~(iota M_2)=2^ω`); also `R(T1_m)<=7·2^m` via the Strassen 7-term
  decomposition, so `R~(T1_m)<=min(2^{ω+m},7·2^m)` and `2^ω<=7<8=2^3` (i.e. `ω<=log_2 7<3`; Strassen
  1969).
- Therefore `R~(T1_m) ∈ [4·2^m, 2^{ω+m}]`. If `ω=2`, CVZ Question 1.3.2
  (odd cycles, bipartite graphs, K4 and graphs obtained by identifying
  nonadjacent vertices — our `G_m` is exactly triangle glued with m copies of
  K2 at the vertex A) gives `R~(T1_m)=4·2^m`. Conversely
  `R~(T1_m)>4·2^m` forces `2^{ω+m}≥R~(T1_m)>2^{m+2}`, hence `ω>2`. The
  converse `ω>2 => R~(T1_m)>4·2^m` is not established here.
- `T2_m = Delta_4(A_1,B,C)⊗Bell^m` (a 3-uniform hyperedge plus m binary
  edges); committed data give `R~(T2_m)=4·2^m` and `Q~=2`. No new `R~`
  endpoint separation is proved.

### 3.2 Fourier / party-permutation identities

Let `H` be the 4×4 Walsh–Hadamard matrix of `F_2^2`; `H^2=4I`. Applying
`H⊗H⊗H⊗H` with integer arithmetic gives:
- `OA_plus`: support 16, all coefficients `16`, equal to `16` times
  `(C,D,A,B)`-party-permuted `OA_plus`. Indeed the dual code of
  `{(i,j,i+j,i+ωj)}` is `{(c+d,c+ωd,c,d)}`, which is the original OA code
  after the party permutation `(A,B,C,D)→(C,D,A,B)`.
- `OA_minus`: support 256 (full), coefficients `14` on the 16 dual-code
  points and `-2` on the other 240 points; all entries nonzero. Thus
  `OA_minus` is locally unitarily (Hadamard) equivalent to a full-support
  (oblique-type) tensor; this is a representation change only.
- `T_trivial`: support 16, coefficients `16`, equal to `16` times the
  `(C,D,A,B)`-permuted `T_trivial` (dual code `{(u,u,c,d):u=c+d}`).
- `T_pauli`: support 64, coefficients `+8` (48 entries) and `-8` (16
  entries) and support 64; not support 16.
Hence the matched phase pairs `OA_+ / OA_-` and `T_trivial / T_pauli` are
distinguished by their Fourier support sizes `16 vs 256` and `16 vs 64`.
This is a basis-dependent monomial/Fourier invariant; general local-GL
inequivalence is not claimed from this alone (committed Wave-4/isospectral
evidence supplies the latter as context).

### 3.3 No graph/hypergraph identification via profile classification

We enumerated all 4-vertex hypergraphs whose hyperedges have alphabet sizes
in `{2,4}`, with every vertex local dimension `4` and total support `16`
(this includes all 2-colour graphs with 4 vertices and degree 2, and all
weighted binary/4-ary hypergraph tensors with local dims 4 and support 16).
Exact Fraction cut-rank computation gives 46 distinct profiles. The OA
profile `[4,16,16,4,16,4,4]` and the twisted profile `[4,4,16,4,16,4,4]` do
not occur; the C4 graph profile `[4,4,16,4,4,4,4]` occurs once. Since cut
profiles are invariant under local GL maps, OA± and T_trivial/T_pauli are
not locally GL-equivalent to any such graph/hypergraph tensor. (Scope:
4-vertex, dims-4, support-16 hypergraphs with edge alphabets 2 or 4.)

### 3.4 F2-linear quotient no-go (party-variable independence)

For `OA^{⊗n}` the party-variable maps from `(I,J)∈F_4^n×F_4^n` are
`I, J, I+J, I+ωJ`. Every pair is jointly surjective over F2: the exact
GF(2) ranks of the stacked maps are 4 for `n=1` (variables 4 bits) and 8 for
`n=2` (variables 8 bits). Consequently no nonzero scalar F2-linear
functional can be a function of two distinct party variables (if
`α(x_i)=β(x_j)` for all `(I,J)` with two independent variables, varying the
other variable forces both zero). A coordinatewise F2-linear local map sends
the support code to a linear image code whose dual has no weight-2 word
between distinct party blocks, so it cannot equal the support code of any
graph/hypergraph tensor with a non-isolated shared edge variable.

For twisted^{⊗n}, the four maps are `I, J, I+J, I+J`: only parties `C,D` are
dependent (stacked rank drops from 4 to 2 for `n=1` and from 8 to 4 for
`n=2`); all other pairs have full rank 4 and 8. Hence a coordinatewise
F2-linear quotient can only create shared scalar variables between `C` and
`D`, yielding a support code separated at `A|...` (min-cut 1 type) and no
connected graph/hypergraph tensor with large min-cut. Scope: this obstruction
applies to coordinatewise F2-linear maps on the support code; arbitrary
complex-linear local maps are not covered (honest limitation).

---

## 4. Obstruction audit: tightness, polystability, quantum/slice/gauge

- **Tightness (standard basis).** Exact rational nullspaces of the tightness
  system `Σ_i u_i(α_i)=0` on all 16 support terms: rank 13, dim 3 for OA+
  and OA- with all four party projections constant on the whole solution
  space; rank 10, dim 6 for T_trivial and T_pauli with parties A and B
  constant on the whole solution space. No injective tight maps exist, so the
  tight-tensor asymptotic-subrank formula cannot be invoked. (Non-tightness in
  every non-monomial basis is not proved.)
- **Balancedness / polystability.** Exact singleton flattening Grams:
  `4·I_4` for every party of OA±, T_trivial, T_pauli, with `norm²=16` and
  normalized flat eigenvalues `1/4`. All four are balanced; by the
  Kempf–Ness polystability criterion (external standard theorem) they have
  closed local-GL orbits and no strict local-GL degeneration to another
  balanced tensor. Degeneration methods therefore cannot lower their `Q~`;
  non-balanced degeneration limits are not classified here.
- **Known spectral points.** Singleton cut ranks are 4; singleton quantum
  functionals are universal spectral points with value `∏ d_i^{θ_i}=4`;
  gauge points take values 4 or 16; laminar upper quantum functionals are
  spectral and on flat tensors equal `∏ r_b^{θ_b} ≥ min_b r_b =4`;
  asymptotic slice rank equals `min_{theta singleton} F^theta = 4` (CVZ Cor.
  5.7). Thus these constructive classes only give `Q~ ≤ 4`, not `<4`, and
  are blind on the matched pairs because their full cut profiles match.
  Exotic ALP26 spectral points could still have values inside `[3,4]` or
  `[sqrt(6),4]`; no explicit values are available.
- **Degeneration:** no degenerate-to-`<r>_4` argument: balanced targets are
  blocked; no non-balanced target with `Q~>3` is constructed.

---

## 5. Endpoint ledger and no-separator verdict

| pair | arity | `Q~` | `R~` | endpoint difference |
|---|---|---|---|---|
| `OA_plus / OA_minus` | 4 | `[3,4] / [3,4]` | `16 / 16` | only via `Q~` inside `[3,4]` (open) |
| `T_trivial / T_pauli` | 4 | `[sqrt(6),4] / [sqrt(6),4]` | `16 / 16` | only via `Q~` inside `[sqrt(6),4]` (open) |
| `T1_m / T2_m` | `m+3` | `2 / 2` | `[4·2^m, 2^(ω+m)] / 4·2^m` | requires `R~(T1_m)>4·2^m`; implies `ω>2`; if `ω=2` equal; converse open |
| `Delta_4 / M_2` | 3 | `4 / 4` | `4 / 2^ω` | iff `ω>2` (open) |
| `Delta_3 / U_3` | 3 | `3 / 3` | `3 / [3,3931/1000)` | iff `R~(U_3)>3` (open) |
| `T_rect / T_rect_conj` | 4 | `[4/3^(3/4),2]` both | `4 / 4` | impossible (conjugation-equal `Delta`) |
| `D4 / Q8` | 4 | `8 / 8` | `20 / 20` | impossible (exact LU equality) |

No declared pair has provably disjoint `Q~` or `R~` intervals; hence no
unconditional universal spectral point separator and no GP1–GP7 price
separator on any declared pair. All intervals intersect.

---

## 6. Exact certificates and check map

`results.json` stores:
- `profiles` (exact Fraction cut ranks for OA±, T_trivial, T_pauli);
- `tensor_squares` (supports 256, pair-code and `A^B` forms);
- `box_certificates` (8 certificates: OA single/`<3>`, twisted single/`<2>`,
  twisted square/`<6>` for both cocycles, OA square product/`<9>` for both
  phases; each records the matching terms, coefficients and last-leg scaling);
- `box_searches` (9 exact DFS results with solutions/nodes/cap/exhaustive);
- `twisted_box_max_by_m` (`1,2,2,6`);
- `cluster_equivalence` (`H` on qubits 1,3 maps P4 to `4·T(G_1)`, profile);
- `graph_family` (`m=1,2,3` independent graph tensor equality, maxcut/mincut,
  crossing-edge counts and `2^{δ}` ranks, m=1 exact profile);
- `fourier` (`H_4`, `H^2=4I`, support/coefficient counts, exact equality to
  16×permuted OA+/T_trivial, full support OA-, support-64 relation not full);
- `hypergraph_profile_classification` (46 profiles, absence of OA/twisted);
- `party_variable_ranks` (GF(2) stacked ranks for n=1,2, all pairs);
- `tightness_standard_basis`, `balanced`;
- `quantum_slice_values` (gauge/singleton/asymptotic slice rank 4);
- `endpoint_table` (7 rows), `open_ledger` (7 items), `sources`,
  `startup_web_search`.
All checks pass (`summary.all_checks_passed`); tests independently recompute
the critical certificates and check manifest hashes/deterministic rebuild.

---

## 7. Honest negatives and limitations

1. Exact `Q~(OA_plus), Q~(OA_minus)` inside `[3,4]` and whether they differ:
   **open**. Monomial boxes at n=2 are maxed at 9; known spectral points give
   4; exact 4 requires an asymptotic construction not available; no lower
   bound >3 is found.
2. Exact `Q~(T_trivial), Q~(T_pauli)` inside `[sqrt(6),4]` and whether they
   differ: **open**. Our box improves the lower bound from `sqrt(5)` to
   `sqrt(6)`; strict equality `Q(T^{⊗2})=6` is only a monomial-box maximum
   (general local maps could yield more).
3. Exact `R~(T1_m)` in `[4·2^m, 2^{ω+m}]`: **open**; only one-way
   `R~(T1_m)>4·2^m => ω>2`; the converse is not proved. `T1_m` is a graph
   tensor but CVZ Question 1.3.2 (`ω(T(G))=f(G)`) is open for non-bipartite
   graphs except the `ω=2`-conditional gluing class.
4. No endpoint separation, no unconditional universal spectral point or
   GP1–GP7 separator; exotic ALP26 points have no explicit values here.
5. Non-monomial basis tightness, non-balanced degenerations, and arbitrary
   complex-linear local maps are not excluded by our obstructions; the
   F2-linear quotient no-go is scoped to coordinatewise linear maps.
6. Bounded searches and finite certificates are not asymptotic proofs;
   several 2026 primary sources are unrefereed preprints; startup and
   secondary-source checks are search-bounded.
7. A secondary auto-generated web answer claiming `Q~(OA)=4` via a 4-term
   diagonal restriction is refuted: `Q(OA±)=3` exactly; the claimed
   restriction cannot exist.

---

## 8. Open ledger

1. `ω > 2` (kept symbolic; no unverified `ω ≥ 9/4` lower bound used).
2. Exact `Q~(OA_plus), Q~(OA_minus) ∈ [3,4]` and equality inside the pair.
3. Exact `Q~(T_trivial), Q~(T_pauli) ∈ [sqrt(6),4]` and equality.
4. Whether `R~(T1_m) > 4·2^m` for some/all `m` (implies `ω>2`), and the
   converse implication from `ω>2`.
5. Exotic universal spectral points (ALP26) with explicit values on declared
   pairs.
6. Non-coordinate / general complex-linear local transformations beyond the
   F2-linear quotient no-go.
7. Exact `Q~(K_4)`, `Q~(T_rect)`, `R~(U_3)>3`, D4/Q8 exact rank, source
   Euclidean price `P_E`, CA bridge.

---

## 9. Sources with exact versions, URLs and theorem numbers

1. **P. Vrana, M. Christandl**, *Entanglement distillation from
   Greenberger–Horne–Zeilinger shares*, arXiv:1603.03964v2 (30 Mar 2016),
   Commun. Math. Phys. 352(2) (2017) 621–627,
   <https://arxiv.org/abs/1603.03964>. Used: Theorem 1 (asymptotic GHZ
   distillation rate equals minimum bipartite log-rank); restated as CVZ
   1609.07476v2 Theorem 1.1.37.
2. **M. Christandl, P. Vrana, J. Zuiddam**, *Asymptotic tensor rank of graph
   tensors: beyond matrix multiplication*, arXiv:1609.07476v2 (10 Sep 2019),
   J. comput. complex. 28 (2019) 57–111,
   <https://arxiv.org/abs/1609.07476>. Used: Definition 1.1.1 (graph tensor
   `T(G)`); Example 1.1.21 and Eq. (4)
   `q(T(G))≤g(G)≤f(G)≤ω(T(G))`; Theorem 1.1.37 (`q_M=q=g`); Question 1.3.2
   (`ω(T(G))=f(G)` known for bipartite graphs; under `ω=2` also for odd
   cycles, bipartite graphs, K4 and graphs glued at nonadjacent vertices);
   Example 1.1.38 / Remark 1.1.39 (order-4 failure of tight entropy formula).
3. **M. Christandl, P. Vrana, J. Zuiddam**, *Universal points in the
   asymptotic spectrum of tensors*, arXiv:1709.07851v3 (26 May 2018),
   J. Amer. Math. Soc. 36(1) (2023) 31–79, DOI 10.1090/jams/996,
   <https://arxiv.org/abs/1709.07851>. Used: Theorem 1.1; Proposition 1.6;
   Example 1.4; Remark 1.2; Theorem 3.30 / Corollary 3.31; Corollary 5.7
   (asymptotic slice rank = min singleton quantum functionals).
4. **J. Zuiddam**, *The asymptotic spectrum of tensors is connected*,
   arXiv:2611.34664v1 (25 Nov 2026), <https://arxiv.org/abs/2611.34664>.
   Used: Theorem 1.1/3.1 (`Delta(T)=[Q~,R~]` closed interval);
   Theorem 1.9/6.8 (laminar upper quantum functionals are spectral points).
5. **M. Christandl, F. Gesmundo, J. Zuiddam**, *A gap in the subrank of
   tensors*, arXiv:2212.01668v2 (24 Nov 2023), SIAM J. Applied Alg. Geom.
   7(4) (2023) 742–767, <https://arxiv.org/abs/2212.01668>. Used: context for
   W-tensor asymptotic subrank and degeneration; no value used from it.
6. **J. Alman, B. Li, K. Pratt**, *The edge of the asymptotic spectrum of
   tensors*, arXiv:2604.01386v2 (27 Sep 2026, FOCS 2026),
   <https://arxiv.org/abs/2604.01386>. Used: Theorem 1.1/Corollary 8.7,
   Proposition 1.9/Theorem 3.22 (exotic spectral points beyond known classes;
   no explicit values on our pairs).
7. **A. Botero, M. Christandl, T. C. Fraser, I. Leigh, H. Nieuwboer**, *On
   quantum functionals for higher-order tensors*, arXiv:2604.18283v2
   (18 Sep 2026), <https://arxiv.org/abs/2604.18283>. Used: Theorem 3.1,
   Theorem 3.14 (lower quantum functionals not spectral outside singleton
   regime).
8. **V. Strassen**, *The asymptotic spectrum of tensors*, J. Reine Angew.
   Math. 384 (1988) 102–152, DOI 10.1515/crll.1988.384.102. Used: Theorem 3.8
   (`Q~=min`, `R~=max`); Eq. (3.10) gauge points.
9. **V. Strassen**, *Gaussian elimination is not optimal*, Numer. Math. 13
   (1969) 354–356, <https://doi.org/10.1007/BF02165411>. Used: 7-term rank
   decomposition of `M_2`, `ω≤log_2 7<3`.
10. **Y. Shitov**, *A counterexample to Strassen's direct sum conjecture*,
    Acta Math. 223 (2019) 1–12, DOI 10.4310/ACTA.2019.v223.n1.a1. Used:
    `R(M_2)=7` context.
11. **J. Dieudonné** (1949) / **H. Flanders**, *On spaces of linear
    transformations with bounded rank*, J. London Math. Soc. 37 (1962) 10–16:
    maximal dimension `N(N−1)` of singular `N×N` matrix spaces; context for
    single-copy algebraic bounds (committed lanes; not re-proved here).
12. **Committed Round-17 lane data used as data only (no imports):**
    `round17_endpoint_exact` (OA `<3>_4` box, K_4/D4/Q8 endpoints,
    `T_trivial/T_pauli` [sqrt(5),4] interval, `T1_m` constructions),
    `round17_k4_subrank` (single-copy subrank/tightness/stabilizer results),
    `round17_interval_subrank` (endpoint bounds, T1_m/T2_m intervals),
    `round17_fourparty` / `round17_fourparty_nonflat` (Bell-lift family,
    T_lq blindness), `round17_balanced_adv` (ratio identity, omega=2
    blindness, T1_m bound), `round17_spectral_adv2`, `round17_isospectral`
    (OA phase non-LU invariant as context).

**Bounded novelty.** The asymptotic-spectrum duality, interval theorem,
graph-tensor mincut/maxcut bounds, tightness/polystability framework,
quantum/support functionals and cluster-state equivalences are standard or in
the cited literature. This lane contributes: the exact `<6>_4` boxes in the
twisted squares and the `[sqrt(6),4]` interval; the exhaustive n=2 monomial
box maxima (6 twisted, 9 OA); the cluster-state square-root identification;
the exact Fourier support/form certificates; the 46-profile hypergraph
obstruction; the coordinatewise F2-linear quotient no-go; the independent
`T1_m=T_2(G_m)` identification and conditional graph-tensor ledger; and the
refutation of the secondary `OA Q~=4` diagonal-restriction claim. No broad
priority claim is made.

---

## 10. Deterministic reproduction and test coverage

`python3 -m experiments.round17_oa_subrank.run_all` writes
`data/results.json` and `manifest.json` with SHA-256 hashes of the results
and of all owned source files (`__init__.py`, `core.py`, `sections.py`,
`run_all.py`, `notes.md`, `claims.tsv`) plus
`tests/test_round17_oa_subrank.py`. The test file checks:
schema/prefix/owner/round; the 14-claim ledger (9 columns, allowed statuses,
owner/round, numeric ids); no float / RNG / clock / numpy / scipy / sibling
import in lane modules and no float or `Fraction(` leakage in results JSON;
manifest hashes against committed files and deterministic rebuild equality;
and independent recomputation of the profiles, box certificates, bounded
exact box searches, cluster equivalence, graph-tensor family identities,
Fourier certificates, hypergraph profile classification, party-variable GF(2)
ranks, tightness/balanced checks, interval arithmetic and endpoint/open
ledger. Bounded exact computations are finite certificates only and never
promote a finite check to an asymptotic theorem; every asymptotic claim is
either a symbolic proof here or a cited external theorem with exact version
and theorem number.
