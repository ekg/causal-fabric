# Round-19 lane `round19_algebra` (prefix `R19ALG-`)

Exact linear specialization of `ROUND19_BRIEF.md` for the necessary-organization
goal.  Owned paths: `experiments/round19_algebra/**`,
`tests/test_round19_algebra.py`.  No sibling module is imported; committed
Round-17/18 results are cited as text only.  Exact arithmetic: Python `int`,
`fractions.Fraction`, finite fields `F2,F3,F5,F7,F11`, symbolic `log2|F|`.
No floats, numpy/scipy, randomness, clock or third-party code in evidence
modules.

All bounded scans are finite certificates only and carry declared caps in
`data/results.json["parameters"]["caps"]`.

---

## 1. Startup sources and provenance (`R19ALG-01`)

Startup `web_search` ran before any lane edit (response id `my1iydfbpzfqk8`),
with follow-up searches `my1j5adg9ouqpd` and `my1j620cc81s7m`; `fetch_content`
response id `my1izba2a8wpzl` covered the primary pages.  One fetch
(`https://pmc.ncbi.nlm.nih.gov/articles/PMC5719630/`) failed (JS-rendered) and
its search snippet is explicitly **not** used as evidence.

| id | source | version / URL | use and caveat |
|---|---|---|---|
| `INGLETON71` | Ingleton inequality | Wikipedia summary of Ingleton 1971, pp. 149-167; https://en.wikipedia.org/wiki/Ingleton%27s_inequality | exact formula; subspace instances re-verified in-lane over F2/F3/Q |
| `KINSER09` | R. Kinser, New inequalities for subspace arrangements | arXiv:0905.1519v3; JCTA 2010 DOI 10.1016/j.jcta.2009.10.014 | abstract read: hierarchy of necessary rank-function inequalities, n=4 recovers Ingleton; higher inequalities not re-derived |
| `YEHL18` | K. Ye, L.-H. Lim, Tensor network ranks | arXiv:1801.02662 (8 Jan 2018); PDF Lemma 3.6 | restriction lemma `tns(G;r;V) cap (W1 tensor...tensor Wd) = tns(G;r;W)`; cited, only flattening-rank shadows recomputed |
| `ZY98` | Zhang-Yeung | IEEE Trans. IT 44(4):1440-1452 (1998) DOI 10.1109/18.681320 | Ingleton is not implied by Shannon inequalities; bibliographic/context only |
| `PGM18` | four-variable entropic Ingleton report | PMC5719630 (JS-rendered, fetch failed) | not used; lane uses its own exact witness |
| `VAMOS` | Vamos matroid | search snippet, MDPI 2227-7390/14/16/3015 | cited only; not re-verified |
| `DFZ05` | linear vs general network-coding regions | secondary pointer (Wikipedia) | cited only; no DFZ network built in-lane |
| `LYC03` | Li-Yeung-Cai | IEEE TIT 2003, PDF snippet | context only |

---

## 2. Declared linear specialization

Let `X = V = F^n` over a declared field `F` (`F2,F3,F5,F7,F11` or `Q`).
An edge message `m_e: V -> F^{k_e}` is a linear map, represented by a matrix
`M_e` (`k_e x n`).  Define

* kernel subspace `K_e = ker(M_e) <= V`,
* dual rowspace `R_e = rowspace(M_e) <= V^*`,
* rank `r_e = dim R_e = rank(M_e) = n - dim K_e`.

For stacked incoming maps `M = [M_i]_{i in In}` one has
`ker(M) = ⋂_{i in In} ker(M_i)` and `rowspace(M) = sum_i R_i`.

* source edge: `K_e supset ⋂_{j in S(e)} ker(I_j)`,
* internal vertex: `K_e supset ⋂_{i in In(v)} K_i`,
* output: `ker(F_j) supset ⋂_{i in In(j)} K_i`,
* capacity: `dim R_e <= c_e` (rank units) or `|F|^{r_e} <= cap_e`
  (class-count units; equal to the brief's `|image(m_e)| <= cap_e`).

### Theorem R19ALG-A (linear factorization; proved)

For linear `M: U -> W` and `L: U -> Z` over a field `F`, TFAE:
(i) `ker M subset ker L`; (ii) `rowspace L subset rowspace M`;
(iii) `∃ A: W -> Z` linear with `L = A M`;
(iv) `rank M = rank [M; L]`;
(v) `dim R_L - dim(R_L cap R_M) = 0`.

*Proof.* (i)=>(iii): `A(Mu)=Lu` is well defined on `image M` because
`Mu=Mu'` gives `u-u' in ker M subset ker L`; extend `A` from a basis of
`image M` to `W`. (iii)=>(i) trivial. (ii)<=>(iii): rows of `L` are linear
combinations of rows of `M`. (i)<=>(iv): adding rows of `L` raises rank exactly
when some row is not determined on `ker M`. (ii)<=>(v) dimension formula. ∎

Machine check (`linear_factorization_theorem`): all `16*(4+16)=320` pairs
(`M` 2x2, `L` 1x2 or 2x2) over F2 agree across all five conditions,
`factor_matrix` returns an exact `A` verified by `A M = L`; declared F3/Q
examples check both a contained and a non-contained `L`.  Caps: 320.

### Theorem R19ALG-B (linear global realization; proved)

Fix topology, boundary linear maps `I_j`, vertex incidence, outputs and rank
caps.  (i) A linear realization exists iff rowspaces `R_e <= V^*` exist with
`R_e subset sum_{j in S(e)} rowspace(I_j)` for source edges,
`R_e subset sum_{i in In(v)} R_i` at vertices,
`rowspace(F_j) subset sum_{i in In(j)} R_i` at outputs, and `dim R_e <= c_e`.
(ii) Every linear realization induces the normalized monotone submodular
rank profile `rho(S)=dim(sum_{e in S} R_e)` on information variables, with
local tightness `rho(In u {e}) = rho(In)` at each outgoing edge.
(iii) Conversely a subspace-arrangement rank profile satisfying all local
tightness equalities and caps gives a linear realization by choosing rowspace
bases as the edge matrices.

*Proof.* (i)=>(ii): factorization Theorem A gives `R_e subset sum In`, hence
`rho(In u {e}) = dim(R_e + sum In) = dim(sum In) = rho(In)`; subspaces give a
polymatroid. (iii): for a representable `rho`, `rho(In u {e})=rho(In)` is
equivalent to `dim(R_e + sum In)=dim(sum In)`, i.e. containment.  Note (ii) is
**not** a characterization inside the polymatroid cone: representability over
the declared field is an extra condition (Section 5). ∎

Machine check (`linear_network_and_organization_gap`): valid F2/F3/Q networks
all pass exact source/vertex/output/cap checks with explicit factor/decoder
matrices; invalid containment and invalid output networks are rejected; the
F2 profile `(s=[1,0], t=[0,1], u=[1,1])` is submodular, monotone, normalized,
and `rowspace(u) subset rowspace(s)+rowspace(t)` iff `rho({s,t,u})=rho({s,t})`.

### Scalar-rank relaxation gap (exact witness)

Incoming `m_in = [1,0]` and outgoing `m_out = [0,1]` over F2 on `V=F2^2`.
The scalar rank relaxation accepts (`rank(m_out)=1 <= 1=rank(m_in)` and even
equality), the rowspace/tightness conditions reject
(`rowspace(m_out) not subset rowspace(m_in)`; `rho({in,out})=2 ≠ 1=rho({in})`).
This is a finite exact organization-gap witness for the declared single-vertex
topology: the relaxation is strictly weaker than exact edge consistency.

### Nonlinear partition realization vs linear cost on `X = F2^2`

`AND(x0,x1)` has 2 classes (`{00,01,10}` and `{11}`, fibers `[1,3]`) so one
1-bit nonlinear message carries it.  Its period subspace
`{l: F(x+l)=F(x) ∀x}` is `{00}` (dim 0), so the minimal linear boundary rank
decoding it is `2 - 0 = 2` (2 bits).  `XOR` has 2 classes, period subspace dim
1 (`{00,11}`), minimal linear rank 1: nonlinear and linear costs agree.  The
AND partition is not a coset partition of any subspace (unequal fibers).  Also
the partition `000|01|10` on `F2^2` has 3 classes, but every F2-linear map has
`|image| = 2^r in {1,2,4}` classes: non-power class counts are not linear over
F2 on the same `X`.  (`R19ALG-04`)

---

## 3. Partition quantities -> subspace ranks (`R19ALG-05`)

| partition quantity | linear specialization | status |
|---|---|---|
| `|image(m_e)|` | `|F|^{r_e}` | proved |
| `log2 |image(m_e)|` (brief cost) | `r_e log2|F|` | proved |
| joint class count on `S` | `|F|^{rho(S)}`, `rho(S)=dim sum_{e in S} R_e` | proved |
| conditional cost `log2 c(S∪{e})-log2 c(S)` | `(log2|F|)(rho(S∪e)-rho(S))` | proved |
| local vertex condition | rowspace containment `<=>` tightness `rho(S∪e)=rho(S)` for representable `rho` | proved |
| `log|image| + log|fiber| = log|X|` | `rank + kernel_dim = n` | proved |
| fiber sizes | all equal `|F|^{n-r_e}` | proved |
| log class-count submodularity | preserved for linear ranks (polymatroid); **lost** for nonlinear partitions | proved |
| raw class-count additive submodularity | lost even for 2 partitions on 4 points | proved |
| partition lattice modularity | **lost** (pentagon sublattice); subspace lattice modular | proved |
| non-coset/unequal fibers, non-power class counts | not linearly realizable on same `X` | proved |
| Ingleton-violating class-count profiles | no linear realization over any field | proved |
| Shannon entropy | not computed here; `log2|image| = Shannon entropy` only when fibers are equal (linear messages) | proved |

Exact witnesses:

* **Raw class-count submodularity fails**: on `X={1,2,3,4}`,
  `pi=(0,0,1,1)`, `sigma=(0,1,0,1)` gives class counts
  `c(pi)=2, c(sigma)=2, c(joint)=4, c(empty)=1`, so
  `2+2 < 4+1` (raw additive submodularity fails; the log equality holds on this
  tiny example because 2*2 = 4*1).
* **Log class-count (brief cost) submodularity also fails** on the 8-point
  witness of Section 4: `c({1,2}) c({1,3}) = 4*5 = 20 < 21 = 7*3 =
  c({1,2,3}) c({1})`.  This is the exact sense in which non-submodularity is
  lost on passing to linear ranks: linear ranks are always submodular, while
  the brief's combinatorial cost `log2|image|` need not be unless fibers are
  equal (as they are for linear messages).
* **Partition lattice non-modular**: pentagon on `X={1,2,3,4}`:
  `a=(0,0,1,2)` (`{1,2},{3},{4}`), `b=(0,0,1,1)` (`{1,2},{3,4}`),
  `c=(0,1,0,1)` (`{1,3},{2,4}`).  `a < b`, `b` incomparable to `c`,
  `a ∧ c = discrete` (4 classes), `b ∨ c = top` (1 class), and
  `c(a)c(c)=6 ≠ 4 = c(a∧c)c(a∨c)`: entropy-unit modularity fails.  For
  subspaces `dim U + dim V = dim(U+V)+dim(U∩V)` holds (F2 example: 2+2=3+1).

---

## 4. Ingleton inequality and representability (`R19ALG-06`)

Ingleton's inequality for four variables (masks `{0}=1,{1}=2,{2}=4,{3}=8`):

```
rho({0})+rho({1})+rho({0,1,2})+rho({0,1,3})+rho({2,3})
  <= rho({0,1})+rho({0,2})+rho({0,3})+rho({1,2})+rho({1,3})
```

In class-count product form (`c=2^H`):

```
c({0}) c({1}) c({0,1,2}) c({0,1,3}) c({2,3})
  <= c({0,1}) c({0,2}) c({0,3}) c({1,2}) c({1,3})
```

* Holds for subspace arrangements over any field (Ingleton 1971).  Verified
  exhaustively on all `5^4 = 625` quadruples of subspaces of `F2^2`
  (0 violations) and on declared F3/Q quadruples (lhs 13 <= rhs 15 over F3;
  16 <= 17 over Q), all profiles submodular.
* **Explicit deterministic partition profile violating Ingleton** on an
  8-point set:
  `p0=(0,0,0,0,1,0,2,3)`, `p1=(0,1,0,1,2,1,1,2)`,
  `p2=(0,0,0,1,2,0,1,2)`, `p3=(0,1,0,1,0,0,0,2)`.  Exact joint class counts
  for masks `1..15`: `4,3,5,3,5,4,6,3,5,5,6,6,6,7,7` (with `c(0)=1`).
  Products: `lhs = 4*3*6*6*6 = 2592`, `rhs = 5*5*5*4*5 = 2500`, so
  `2592 > 2500`: the class-count cost violates Ingleton (and, as noted in
  Section 3, fails submodularity too).
  *No linear realization over any field matches this profile*: if a linear
  realization over `F` gave the same joint class counts, its rank function
  `rho(S)=log_{|F|} c(S) = log2 c(S)/log2|F|` would be a positive multiple of
  a subspace rank function; Ingleton is homogeneous and holds for all subspace
  arrangements over all fields, contradiction.  (Moreover the counts include
  3,5,7, which are not powers of a single prime power, so quantization fails
  independently.)
* **Field-dependent representability**: `U_{2,4}` (4 elements, rank 2) is not
  representable over F2 (only 3 nonzero vectors/lines in F2^2; all `3^4=81`
  ordered quadruples were scanned, 0 pairwise-independent ones), but is
  representable over F3 and Q by `(1,0),(0,1),(1,1),(1,2)` (all 6 pairs have
  rank 2).  Thus "linear representability" is field-dependent even for the
  smallest rank-2 matroid.
* Cited but not re-proved: Kinser's `n>=4` subspace-arrangement inequalities;
  Vamos `V8` non-representability/Ingleton violation/non-almost-entropic;
  Zhang-Yeung non-Shannon inequalities; DFZ linear-vs-nonlinear network-coding
  regions.

---

## 5. Recoveries (`R19ALG-07`, `R19ALG-08`)

### GF(2) CA transfer ring (recovered; committed `R18CC4-01` cited as text)

`R_n = GF(2)[S]/(S^n+1)`, `(P_p x)_i = sum_{e in supp p} x_{i+e mod n}`.
`M_p` is the multiplication matrix.  Exact checks for `n=4,5,6` over all
`1..2^n-1` rules: `rank_F2(M_p) = n - deg gcd(p, S^n+1)` (0 mismatches over
15+31+63 rules), `M_p M_q = M_{pq}` (ring multiplication = transfer
composition/factorization), and Rule 150 `p = 1+S+S^{n-1}` is a unit for
`3` not dividing `n` (`n=4,5,7,8`, rank `n`, `M_p M_{p^{-1}} = I`) and not a
unit for `n=6` (rank 4 < 6).  This is the linear specialization of Theorem A
on a commuting group-algebra layer; the committed `R18CC4-01` support convention
matches exactly.

### Cut-rank / rank-nullity (recovered; committed `R17ADV` cited as text)

* Rank-nullity `rank(m) + dim ker(m) = n` over F2/F3/F5/Q: exact, the linear
  analog of `log|image| + log|fiber| = log|X|`.
* Graph-state cut-rank: for `n=3` all 8 graphs (48 cuts) and `n=4` graphs `C4`
  and `K4` (28 cuts), `rank_Q(flattening_S) = 2^{rank_F2(A[S,S^c])}` with 0
  mismatches (76 cuts).  Recovers the committed `R17ADV` cut-rank =
  `log2` Schmidt rank statement on small graphs as a GF(2) subspace profile.
* **Honest non-recovery**: the Round-18 CA layout-wise inverse-pair radius
  uncertainty `R18CAA-06`/`R18CA2D-05` is a Laurent-support/radius inequality;
  it is not a subspace-dimension relation and is not claimed here.

### Tensor restriction and flattening spectra (`R19ALG-08`)

* Restriction lemma cited: Ye-Lim Lemma 3.6
  `tns(G;r;V) cap tensor_i W_i = tns(G;r;W)`.
* Tensor-map identity verified exactly over Q on `GHZ_3` for cuts
  `[0],[0,1],[0,2],[1]` and three local-map patterns:
  `flatten_S((A_1⊗A_2⊗A_3)T) = (⊗_{i∈S} A_i) flatten_S(T)
  (⊗_{i∉S} A_i)^T`, hence `rank` cannot increase under local maps (exact
  monotonicity check).
* Complete labeled flattening spectra computed over Q:
  `GHZ_4` and `W_4` both have rank 2 on every nontrivial cut (masks 1..14),
  rank 1 on empty/full; `GHZ_3`, `W_3`, and the `K3` graph state similarly all
  rank 2 on nontrivial cuts, rank 1 at boundaries.
* Restriction witness: applying `R=[[1,0],[0,0]]` on leg 0 of `W_4` leaves all
  14 nontrivial cut ranks non-increasing and strictly drops masks `1` and `14`
  (each 2 -> 1); invertible `A=[[1,1],[0,1]]` preserves all 14 ranks.
* Flattening ranks need not be a polymatroid: the exact integer tensor
  `T_flatten_submod=(0,1,0,0,1,0,0,1,1,0,1,1,1,0,1,0)` (dims `2^4`) has raw
  flattening profile `{0:1, 1:2, 2:2, 3:4, 4:2, 5:4, 6:3, 7:2, 8:2, 9:3,
  10:4, 11:2, 12:4, 13:2, 14:2, 15:1}` with raw failures (e.g. masks
  `(1,2): 2+2 < 4+1`) and **normalized interior** failures (e.g. masks
  `(7,11): 2+2 < 1+4` with `rho(0)=0`).  Thus the flattening-rank cut profile
  is a different object from the subspace-arrangement rank `rho(S)=dim sum R_e`
  (always a normalized monotone submodular polymatroid).

---

## 6. Machine ledger, honest negatives, open problems (`R19ALG-09`)

Machine ledger in `data/results.json["checks"]["machine_ledger_and_open"]`:
7 proved entries, 4 recovered entries, 1 conjectural entry, 4 open entries.

**Honest negatives**

* No multi-edge network cost separation between nonlinear deterministic and
  linear realization was constructed in-lane; the separation is at the
  single-edge behavior (`AND` vs linear rank 2) and the 4-message
  class-count profile level (Ingleton violator).
* Round-18 CA radius/support uncertainty is not recovered (different
  structure).
* The 8-point Ingleton witness was found by bounded offline search and
  verified deterministically; no exhaustive classification of all partitions
  of an 8-point set was performed.
* VAMOS, ZY98, DFZ05, LYC03, PGM18 are contextual citations only; the PMC page
  fetch failed.
* All finite checks are bounded by `CAPS`; no finite scan is promoted to an
  all-`n` theorem.

**Open / conjectural**

* (conjectural) linear-rank inequalities (Kinser hierarchy) strictly inside
  the polymatroid cone for all `n>=4`; completeness open.
* (open) explicit network-level nonlinear-vs-linear cost gap under the exact
  BRIEF topology/capacity model.
* (open) complete characterization/complexity of linearly representable
  polymatroids over a declared field and of the linear organization gap.
* (open) multi-edge network realizations of non-submodular/Ingleton-violating
  partition profiles.
* (open) recovering CA support/radius inequalities as rank statements.
