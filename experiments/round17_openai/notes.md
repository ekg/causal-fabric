# Round-17 lane `openai` — direct primary-source audit of the original OpenAI tensor-geometry proofs

Owner: `round17-openai` · prefix `R17OPENAI-` · round 17 ·
owned paths: `experiments/round17_openai/`, `tests/test_round17_openai.py` ·
runner: `python3 -m experiments.round17_openai.run_all` ·
tests: `python3 -m pytest -q tests/test_round17_openai.py`.

This lane is a direct primary-source reconstruction and audit. It fetches and
hashes the original OpenAI tensor-geometry artifacts (PDFs, LaTeX build
sources, Lean scope docs, Lean Comparator/flat-law files), records exact
URLs/versions/byte counts/SHA-256 hashes and exact printed theorem/section
numbers, reconstructs the Euclidean theorem chain and proof steps, isolates
unverified premises, and checks every algebraic claim that can be checked
exactly. It imports no sibling lane and edits no shared tool, sibling lane,
root `claims.tsv`, or source ledger.

All arithmetic in `core.py` is exact: `fractions.Fraction`, Python integers,
the biquadratic ring `Q[r,u]/(r^2-2, u^2-(d-1))` with real embedding
`r=sqrt(2), u=sqrt(d-1)`, and prime-exponent vectors for log product formulas.
No floating-point number appears anywhere in `results.json`; bounded finite
scans are labelled supporting certificates and never replace the symbolic
arguments.

---

## 0. Startup `web_search` verification

At startup `web_search` was queried with

```
OpenAI "Euclidean geometry in the asymptotic spectrum of tensors" Theorem 1.1 metric-geometric price spectral flat
```

It returned provider `openai`, 5 results (GitHub `openai/math` build/intro.tex,
the mathcommunity revised PDF, the GitHub preprint tree, and two PDF pages),
and response id **`my08xx49ha0k8o`**. This is recorded in
`results.json["web_search_startup"]` and asserted by the tests. Artifact
bytes were then fetched with `curl` on **2026-12-23** and hashed directly; all
PDF/Lean-doc hashes equal the Round-16/Round-17 ledger values.

---

## 1. Provenance: exact URLs, versions, bytes, SHA-256

Every artifact record is in `results.json["provenance"]` (with URL, version,
bytes, SHA-256, kind, fetch date and notes). Summary of the primary PDFs and
Lean documents:

| artifact | version | bytes | SHA-256 |
|---|---|---|---|
| Euclidean revised PDF (mathcommunity Dec 10 revision) | 87 pp. | 872377 | `c47ed2b56e4605fb957562dcfc4c1b89aa675f66085d877992b838f65abce239` |
| Euclidean original PDF (openai/math Nov 24) | 86 pp. | 861799 | `7800f8d812fefb03a080baf10662fa905cb932aaa3da94c8897eb8477fc385e5` |
| Matrix multiplication `nine fourths` PDF | Nov 24 2026, 111 pp. | 1075142 | `ddde9ab7755596c6f0210c148985f9761f2c291582e4d0a045987ad1766e5a01` |
| Arithmetic tensor geometry PDF | Dec 11 edition (PDF dated Dec 9), 104 pp. | 1113805 | `532b755b3da3966c6bcca40d8fc0ecbace19c87170c0ee0eb41456185f763a68` |
| Adelic comparison PDF | Dec 11 edition (PDF dated Dec 9), 218 pp. | 2118817 | `aba24566c27884a0f6a8759927da9ba260f192465ff43f74e4b3d2bd9ab4b7d9` |
| Simultaneous adelic comparison PDF | Dec 14 2026, 162 pp. | 1300293 | `d400b721522aebdc2983d95606d46dbabc8948c830ad9e5718b8d01ff70caa02` |
| `lean/docs/379.md` | openai/math main | 9679 | `46db2c1905f4687a732cba2eb11f50777fb5b64aefc99b9f5a3b4824cb7e1a8c` |
| `lean/docs/107.md` | openai/math main | 1972 | `31d88810902fccb13f04d0e60e992cc5e2726d36379d4c4806391b96156ec01d` |
| `lean/docs/382.md` | openai/math main | 7353 | `261dd4017a88163863643474f11802241f4a58c1850d114142d40609b10ce56a` |
| `lean/docs/385.md` | openai/math main | 1968 | `20a1564b9ba42881dbe85cf2f0122c903132e59c763ddcaea426afc5c3eed29a` |
| `ComparatorChallenges/MatrixExponent.lean` | mathcommunity main | 4504 | `a56cd2267e261903bb62e18eaa4f4663c81dfea83510f20eb19617a42e640534` |
| `SpectralBooks/SpectralFlatLaw.lean` | mathcommunity main | 5898 | `b6e4a67710c1dae1852e9906a171150cc40dbca87ceb1ee33e8d918d57ee44d3` |

Key LaTeX build sources (fetched from
`https://raw.githubusercontent.com/openai/math/main/preprints/<slug>/build/...`)
and their hashes are also in `results.json["provenance"]`; e.g. original
Euclidean `intro.tex` `d954afc0…`, `prices.tex` `46297bc9…`, `curvature.tex`
`917a2c4c…`, `ew.tex` `c32803ed…`, `hilbert.tex` `1747ba05…`,
`crossing-appendix.tex` `a7a7466f…`, and ATG/Adelic/Simultaneous single-file
`main.tex` `e2535996…` / `d64a5cd8…` / `78ff1602…`.

### 1.1 Euclidean Dec-10 revision diff (direct)

All 25 Euclidean `build/` files were fetched from both `openai/math` and
`mathcommunity/oai-math-revised`. Five differ: three mathematical/remark files
`intro.tex` (+26 diff lines), `prices.tex` (+29), `ew.tex` (+20), plus two
metadata/style files `references.bib` (+43 bibliography entries) and `style.tex`
(author/date/hypersetup and `\newtheorem*{remark*}`); the other 20 build files
are byte-identical (including `locators.tex`, the 0-byte predetermined-number
file).

- `intro.tex` adds one paragraph in §1.2 on diversities (Bryant–Tupper 2012 /
  2014 / linear 2026, hypergraph cut applications).
- `prices.tex` adds one unnumbered remark after eq. (2.1), identifying `δ` as
  a diversity/semidiversity and citing Bryant–Tupper 2014 Theorem 4.
- `ew.tex` adds one unnumbered remark before Theorem 5.3, identifying `W` with
  the mean-width diversity and citing Bryant–Tupper 2014 §2.1/Prop. 7.

No theorem/lemma/proposition statement, hypothesis, equation label or number
changes. A naive printed-number occurrence count changes from 209 to 211 only
because the new remarks contain two extra cross-references to "Theorem 5.3"
and "Proposition 5.2"; no new statement label appears. Page count grows 86→87
and pages after the intro shift by +1 (e.g. Theorem 1.1 p.2→p.2; Theorem 1.2
p.3→p.4; Theorem 3.1 p.11→p.12; Theorem 4.3 p.21→p.22; Theorem 5.3 p.25→p.26;
Theorem 6.1 p.27→p.28). **No mathematical correction found.**

---

## 2. Euclidean primary text: statements, hypotheses, normalization

The full structured map is `results.json["theorem_map"]` (44 entries, acyclic
dependency DAG; exact page/printed number/label/hypotheses/statement/proof
route/Lean scope). Core statements:

### 2.1 Theorem 1.1 (`thm:main`, §1, revised p.2)

Let `k` be any field and `K` any real Hilbert space. There is a compatible
assignment `H(T;x)` to every tensor over `k` and every placement
`x=(x_1,…,x_r)` in `K` such that:

1. a binary wire between `u,v` costs `||u-v||`; more generally
   `H(Δ_S(q))=W(S) log_2 q` for every nonempty finite `S⊂K` and integer `q≥1`;
2. for each finite `S⊂K` of positive diameter there is a spectral point `F_S`
   with `H(T;x)=W(S) log_2 F_S(T)` for every tensor placed in `S` (group the
   indices at each site and adjoin a one-dimensional factor at each unused
   site; enlarging `S` leaves `H(T;x)` unchanged);
3. for each nonzero `T`, `H(T;x)` depends on `x` only through labeled
   distances `||x_i-x_j||`, and `H(T;t x)=t H(T;x)` for `t≥0`.

**Normalization.** `W(S)` is the mean width of `conv(S)`: average projection
length over uniform directions in the affine span, multiplied so a segment has
its own length and a singleton has width zero. Equivalently
`W(S)=sqrt(2π) E max_{s∈S} <g,s>` for a standard Gaussian `g` in `span(S)`;
translation invariant and unchanged by isometric embedding. For a planar
polygon `W(K)=perimeter(K)/2` (segment counted twice in the perimeter); for a
triangle half its perimeter; for a segment its length.

### 2.2 Theorem 1.2 (`thm:flats`, §1.3, revised p.4)

Over every field there is a spectral flat of every positive finite dimension.
A spectral flat of dimension `d` is a copy of `R^d` with compatible spectral
prices whose binary wires cost Euclidean lengths. Its proof occupies Parts
II–III, §7–16.

### 2.3 Supporting chain and exact printed numbers (revised PDF pages)

| result | title | § | page | label |
|---|---|---|---|---|
| Lemma 2.1 | Closure at a fixed placement | 2 | 10 | `lem:spectral-closure` / `lem:border-test` |
| Lemma 2.2 | Strict spectral comparison | 2 | 11 | `lem:spectral-comparison` |
| Lemma 2.3 | Field comparison / scalar extension | 2 | 12 | `lem:comparison` |
| Theorem 3.1 | Exact extension | 3 | 12 | `thm:extension` |
| Lemma 3.2 | One index | 3 | 15 | `lem:wire-one-index` |
| Proposition 3.3 | Joint convexity of placement | 3 | 15 | `prop:joint-convexity` |
| Corollary 3.4 | Geodesic extension | 3 | 17 | `cor:spectral-geodesic` |
| Theorem 4.1 | Shifted crossing | 4 | 17 | `thm:crossing` |
| Lemma 4.2 | Norm rigidity | 4.2 | 21 | `lem:norm` |
| Theorem 4.3 | Curvature (CAT(0)) | 4.3 | 22 | `thm:geometry` |
| Lemma 4.4 | Squared midpoint inequality | 4.3 | 22 | `lem:catzero` |
| Lemma 5.1 | Homogeneous flat prices | 5 | 24 | `lem:homogenization` |
| Proposition 5.2 | Copying a common label | 5.1 | 25 | `lem:submod` |
| Theorem 5.3 | Mean width of a shared label | 5.2 | 26 | `thm:flatlaw` |
| Lemma 5.4 | Approximation by triangle support functions | 5.2 | 27 | `lem:triangle-density` |
| Theorem 6.1 | Isometry-invariant spectral prices | 6 | 28 | `thm:hilbert` |
| Corollary 6.2 | Sharp common crossing exponent | 6.1 | 30 | `cor:crossing-sharp` |
| Lemma 7.1 | Field transfer | 7 | 31 | `lem:field-transfer` |
| Theorem 9.2 | Routing under maximal flat dimension | 9 | 34 | `thm:protocol` |
| Theorem 10.1 | Approximation at logarithmic payload width | 10 | 48 | `thm:cheaptag` |
| Proposition 11.2 | Port graphs | 11 | 56 | `prop:ports` |
| Theorem 12.1 | Conversion of a fixed motif | 12 | 60 | `thm:conversion` |
| Theorem 13.1 | Iterated compression | 13 | 64 | `thm:compressor` |
| Proposition 14.1 | Descent with tagged-permutation gates | 14 | 72 | `prop:oracle-descent` |
| Theorem 15.1 | Amortized simulation | 15 | 75 | `thm:collapse` |
| §16 | Diagonal argument concluding Theorem 1.2 | 16 | 78 | `sec:diagonal` |

(Original Nov 24 pages are 0/1 earlier after the intro; exact pairs are in
`results.json["euclid_revision_diff"]["page_shift_examples"]`.)

---

## 3. Proof reconstruction and gaps

### 3.1 Part I chain (geometry from algebra)

1. **Spectral points / prices (§2).** `F(0)=0,F(1)=1`; restriction-monotone;
   `F(X⊗Y)=F(X)F(Y)`; `F(X⊕Y)=F(X)+F(Y)`. `H=log_2 F`, `δ(S)=H(Δ_S(2))`,
   `d(a,b)=H(E_{ab}(2))`. Diagonal scaling `H(Δ_S(q))=δ(S)log_2 q`. Tree
   bounds `diam(S)≤δ(S)≤tree length`; transport inequality
   `|H(T;x)-H(T;y)|≤Σ d(x_i,y_i)log_2 q_i`; ordinary-sum inequality
   `H(Σ T_i)≤δ(S)log_2 Σ 2^{H(T_i)/δ(S)}≤max H(T_i)+δ(S)log_2 m` (eq. 2.5).
2. **Closure and comparison (§2).** Lemma 2.1 expands `T^{⊗n}` in monomials
   and applies the ordinary-sum bound; Lemma 2.2 is Strassen strict spectral
   comparison; Lemma 2.3 is field transfer of possible joint spectral values.
3. **Exact extension and convexity (§3).** Theorem 3.1 extends a spectral
   point by a new party at any split distance, and identifies the star minimum
   `g_F(w)=min_{F'}Σ w_i d_{F'}(p,i)`. Exterior algebra identity
   `D_j L_i+L_i D_j=δ_{ij}I` over `Z` (also characteristic 2) gives Lemma 3.2
   one-index log-convexity; Proposition 3.3 iterates it and halves difference
   ranges to get joint convexity; Corollary 3.4 builds a complete uniquely
   geodesic spectral extension.
4. **Shifted crossing and CAT(0) (§4).** Theorem 4.1 gives, over `Z`, an
   ordinary-sum decomposition of two wires `E_{X+X-}(d_X)E_{Y+Y-}(d_Y)=T_++T_-`
   with cut flattening ranks at most `2^{n sqrt(S±δ)+o(n)}`, `S=t^2+u^2`.
   The appendix `crossing-appendix.tex` proves it via free-fermion/vertex
   algebra normal ordering, a determinant `C_{IJ}`, Vandermonde unimodularity
   and state counting `log_2 D(H)~c sqrt(H)` (imported background: Kac–Wang;
   crossing ideas of Anthropic `2610.00577v1` App. B and Khoruzhii
   `lemmata.iol.berlin/crossing-decomposition`). Lemma 4.2 (norm rigidity)
   uses the crossing tradeoff to force the parallelogram law on spectral normed
   planes; Lemma 4.4 gives the squared midpoint inequality via an ultralimit
   sector argument; Theorem 4.3 concludes every complete geodesic spectral
   space is CAT(0), and every spectral space embeds in a Hadamard spectral space.
5. **Flat law (§5.2).** Theorem 5.3 proof steps:
   - Lemma 5.1 homogenizes flat prices: convexity + translation bound force
     translation invariance; `H(T;tx)/t` nondecreasing and bounded, limit as
     `t→∞` is homogeneous with the same wire distances (compactness for
     spectral-point normalization).
   - Adding one leg inside `conv(V)` leaves `δ(V∪{z})` equal to `δ(V)` by
     convexity and local copying; `δ` depends only on the convex hull.
   - In the homogeneous case, vertex-pair placement pieces give Minkowski
     subadditivity; hence Hausdorff Lipschitz continuity.
   - Segment additivity `δ(K+[0,mv])≤δ(K)+m(δ(K+[0,v])-δ(K))` by
     Proposition 5.2 telescoping, with lower bound `m|v|` from a wire.
   - Triangle upper `δ(T)≤per(T)/2` from three identity wires and a
     3-AP-free set (Behrend), giving
     `2δ({a,b,z})≤d(a,b)+d(b,z)+d(z,a)`.
   - Triangle lower: `T+(-T)` is the Minkowski sum of the three oriented edge
     segments; segment additivity gives
     `δ(K)+2W(T)=δ(K+T-T)≤δ(K+T)+W(T)≤δ(K)+2W(T)`, hence
     `δ(K+T)=δ(K)+W(T)`.
   - Lemma 5.4 proves triangle support functions are uniformly dense in
     `C(S^{D-1})` via signed measures, difference quotients, Gaussian
     `b(a)=E|G_1+a|` even derivatives and Riesz/Hahn–Banach; Hausdorff
     Lipschitz + additivity on triangles gives `δ(K)=W(K)`.
   - Finally, for the original (non-homogeneous) price, `δ(tK)/t` is
     nondecreasing; both endpoint limits `t↓0` and `t→∞` are homogeneous
     systems with the same wire distances, so the homogeneous case evaluates
     both endpoints as `W(K)`; hence `δ(K)=W(K)` at `t=1`. The factor
     `log_2 q` follows from diagonal scaling.
6. **Hilbert extension (§6).** Lemma 5.1 on flats `R^N`; transport bound
   `|H_N(T;x)-H_N(T;y)|≤Σ b_i||x_i-y_i||`; Gaussian `A=G/√N` has
   dimension-independent variance bound (`2 Var f(G)≤(π²/4)L²` via the
   rotating-Gaussian identity), polar factor `J=A(A^*A)^{-1/2}` nearly
   isometric; a subnet over triples `(E, finite comparisons, q)` converges by
   Tychonoff compactness; for each finite `S` of positive diameter
   `F_S(T)=2^{H(T;x)/W(S)}` is a pointwise limit of spectral points from
   Theorem 5.3, hence a spectral point. This proves Theorem 1.1 conditional on
   Theorem 1.2.

### 3.2 Parts II–III (Theorem 1.2)

§7–16 (~60 pages): field transfer to a finite field with largest flat
dimension `k`; cube exclusion; bounded-degree port graphs from nonlinear
spectral calculus; routing/probing protocol; tagged-permutation approximation
at logarithmic width; network compression; exact descent; amortized
simulation; diagonal argument on external wires deriving the contradiction.
This is the largest unverified input of the whole Euclidean package. No gap
was found in the flat-law argument itself, but the flat law and Theorem 1.1
both inherit the status of this unverified argument.

### 3.3 Honest gap/premise register

- **G1 (principal):** Theorem 1.2 is a ~60-page unverified preprint
  contradiction proof; no independent human check was found in the audited
  sources. Everything conditional on Theorem 1.2 stays conditional.
- **G2:** Theorem 4.1's appendix proof is self-contained in outline but uses
  formal free-fermion/vertex-algebra normal ordering with infinite-mode limits
  and imported crossing ideas; not independently verified line by line.
- **G3:** Theorem 6.1's construction of `H` is non-constructive
  (subnet/Tychonoff/choice), non-canonical, and proves existence, not
  uniqueness. It also relies on the asserted compactness/closedness of the
  spectral-point space from §2 (plausible, not independently formalized here).
- **G4:** Lean formalization gap: docs 379 reports finite-dimensional
  Euclidean price construction and a finite-dimensional convex Euclidean
  chart mean-width law under an explicit `CAT(0)`/joint-convexity input;
  `SpectralFlatLaw.lean` takes `JointlyConvexDiagonal` as a hypothesis. The
  infinite-dimensional real Hilbert extension is explicitly unformalized.
  The mathcommunity caveat quoted in the Round-16 ledger states that nobody has
  checked whether the Lean statements say what the papers claim.
- **G5:** Lemma 5.4 is analytic (differentiation under a signed-measure
  integral; Riesz/Hahn–Banach); no gap found, not machine-checked here.

---

## 4. Key verdicts (`results.json["verdict_ledger"]`)

### V-1. Does the source Euclidean price `P_E` exist / is it well-defined as a spectral point?

**Honest answer: not as a canonical single spectral point.**
Conditional on the preprint proof (Theorem 1.2 + Part I chain), Theorem 6.1
constructs **at least one** compatible price assignment `H` on any real
Hilbert space, using a non-canonical subnet/Tychonoff compactness argument and
arbitrary choices of isometric maps `J`. For each finite `S` of positive
diameter it then yields a spectral point `F_S=2^{H/W(S)}`. The theorem does
not assert uniqueness of `H` or of `F_S` on non-diagonals, and `F_S` is
normalized differently for different `S`. The source ecosystem itself uses
the pointwise supremum `P` over all compatible systems (ATG Theorem 1.1), which
confirms that non-diagonal values are not pinned by the theorem. What **is**
forced uniquely on any compatible system is the shared-label/diagonal law:
`H(Δ_S(q))=W(S)log_2 q` (Theorem 5.3 / Theorem 1.1(1)).

Thus: "P_E does not exist" would misstate the conditional construction;
"there is a single source-determined P_E spectral point with definite values on
general tensors" is not supported. The precise statement is: an existential
non-canonical family `(H,F_S)` exists conditionally on Theorem 1.2; its
non-diagonal values are underdetermined by the source text.

### V-2. Can the flat law be derived or refuted from the proof itself?

Derived conditionally: Theorem 5.3's proof chain in the primary text is
complete-looking, and our step-by-step reading found no gap in the flat-law
argument itself. It is not independently verified; it inherits unverified
Theorem 1.2 and Theorem 4.1. Lean docs 379 formalizes only the finite-dim
convex Euclidean chart case under assumed joint convexity in a CAT(0) space;
infinite-dimensional Hilbert extension is unformalized. Nothing in the proof
refutes the flat law.

### V-3. Values at `d=2`

Let `S` be the unit equilateral triangle (all pairwise distances 1), so
`W(S)=3/2` and `W(edge)=1`. Base-2 logarithms. Definitions (matching ATG after
index shift): `Y_d=Δ_{ABC}(d)`, `U_d=Σ_{j=1}^{d-1}(|0,j,j>+|j,0,j>+|j,j,0>)`,
`D_d=√(d-1)|000>+√2 Σ_{j=1}^{d-1}|jjj>`.

- Flat law: `H(Y_2)=(3/2)log_2 2=3/2`, `F_S(Y_2)=2`.
- GL equivalence: `D_2=(diag(1,√2)⊗I⊗I)Y_2`, invertible, so
  `H(D_2)=H(Y_2)=3/2`, `F_S(D_2)=2`.
- `U_2=|011>+|101>+|110>` (the three-qubit W state).
  - Lower: `<0|_A U_2=|11>=Δ_{BC}(1)`, price `log_2 1=0`, so
    `F_S(U_2)≥1`.
  - Ordinary-sum bound: `U_2=T_BC+T_AC+T_AB` with three dimension-1 wires of
    price `0`; bound `F_S(U_2)≤3`.
  - Border closure: the exact polynomial identity
    `(e_1+ε e_0)^{⊗3}-e_1^{⊗3}=ε U_2+ε^2 V_2+ε^3 V_3` (verified
    coefficientwise in `border_degeneration_U2`) expresses `U_2` as a Zariski
    limit of scalar multiples of differences of two simple tensors, each with
    spectral value `≤2`; Lemma 2.1 gives `F_S(U_2)≤2`.
  - Hence `F_S(U_2)∈[1,2]`. Because the closure upper bound equals the target
    `F_S(Y_2)=2`, strict separation `F_S(Y_2)>F_S(U_2)` is **not derived**;
    the source proof is compatible with equality. Exact `F_S(U_2)` is
    underdetermined by the source. At `d=2`, `B(D_2)=B(U_2)` equals
    `{(2/3,1/3)}` at each labeled cut, while `B(Y_2)` is flat `(1/2,1/2)`.

### V-4. Values at `d=3`

- Flat law: `H(Y_3)=H(D_3)=(3/2)log_2 3`, `F_S=3`.
- `U_3` is the little Coppersmith–Winograd tensor `cw_2`.
  - Lower: `<0|_A U_3=Δ_{BC}(2)` (wire of dimension 2, price 1); its
    normalized value is `F_S=2^{1/(3/2)}=2^{2/3}`, so
    `F_S(U_3)≥2^{2/3}`.
  - Upper via ordinary sum: `F_S(U_3)≤3·2^{2/3}`. Known border rank `4`
    (source-reported CGLV) gives `F_S(U_3)≤4`, still above 3.
  - Exact comparisons in cubes: `4<27<108`, so bounds straddle 3; no strict
    separation is derived. Exact `F_S(U_3)` is underdetermined by the source.
  - The log-gap between `H(Y_3)` and the ordinary-sum upper bound is exactly
    `-1`: ratio `d^3/(27(d-1)^2)=27/108=1/4`, `(1/2)log_2(1/4)=-1`.
- At `d=3`, `D_3=√2·Y_3` and `U_3` both have flat fuzzy spectrum `1/3` at all
  three labeled cuts, so `B(D_3)=B(Y_3)=B(U_3)` (balanced case).

### V-5. The claimed `d≥25` separation

**Supported only as a conditional consequence of Theorem 1.1 and eq. (2.5),
not unconditional, and not as an actual first threshold.**

For `U_d=T_BC+T_AC+T_AB`, each padded wire has `H(T_i)=log_2(d-1)` on the
unit equilateral triangle (`W(edge)=1`), so the ordinary-sum bound gives

```
H(U_d) <= (3/2) log_2( 3 * 2^{log_2(d-1)/(3/2)} )
        = log_2(d-1) + (3/2) log_2 3
        = (1/2) log_2(27(d-1)^2).
```

In normalized spectral-point values `F_S(U_d)≤3(d-1)^{2/3}` whereas
`F_S(Y_d)=F_S(D_d)=d` (using GL equivalence `D_d↔Y_d`). Strict separation
`d>3(d-1)^{2/3}` is equivalent to

```
g(d) := d^3 - 27(d-1)^2 > 0.
```

Exact certificate: `g(d+1)-g(d)=3d^2-51d+28=3d(d-17)+28 ≥ 28 > 0` for every
integer `d≥17`; exact values `g(2)=-19`, `g(16)=-…`, `g(24)=-459`,
`g(25)=73`, `g(26)=701`; finite table `2≤d≤24` all negative. Hence
`g(d)>0 ⇔ d≥25`. At `d=25`, `25^3=15625 > 15552=27·24^2` (difference 73) and
the log gap is `(1/2)log_2(15625/15552)>0`.

So for **every** compatible Euclidean system `H` (and for the supremum `P`),
`H(D_d)=H(Y_d)>H(U_d)` for all `d≥25` **conditional on Theorem 1.1/1.2**.
The primary texts do not print `25`: ATG §1.1 states the same displayed upper
bound and says only "the gap therefore tends to infinity with d". The actual
first separation threshold is open: `d=2` closure bound meets the target, `d=3`
bounds straddle 3, and `d=4..24` are not decided by this inequality. Claiming
`d=25` is the actual threshold is refuted as an overclaim.

### V-6. ATG `U` vs `Y` comparison and full spectra

ATG compares `Y=D_{x,w,y}(d)` and
`U=Σ_{j=2}^d(e_1⊗e_j⊗e_j+e_j⊗e_1⊗e_j+e_j⊗e_j⊗e_1)`. Its sentence "Both
tensors have rank `d` across every nontrivial cut" is exact for **cut ranks**:
verified by disjoint row supports for `U` and diagonal supports for `Y` at
`d=2,3,4,5,25`. But full labeled spectra differ for `d≠3`: `Y` is flat `1/d`;
`U` has normalized spectrum `{1/3 (mult 1), 2/(3(d-1)) (mult d-1)}`; equality
holds iff `d=3`. Thus the Round-17 full-spectrum matched pair uses `D_d`,
which has the same Gram/spectrum as `U_d` by construction and is locally
GL-equivalent to `Y_d`. Field scope: `D_d↔Y_d` needs `sqrt(2)` and
`sqrt(d-1)` in the field with `char≠2` and `d-1≠0`; over `R/C` this holds for
all `d≥2`; over `Q` the rational matched pair at `d=3` is `Y_3` vs `U_3`
(and `D_2` vs `U_2` needs `Q(sqrt(2))`). Characteristic 2 breaks the weighted
diagonal construction.

### V-7. Arithmetic/adelic claims (primary-text-limited audit)

- **ATG** (Dec 11; 104 pp.; Theorem 1.1 p.2; Cor 1.2 p.3; Theorem 2.1 p.6):
  Theorem 1.1 asserts compatible planar spectral functionals with
  `H(D_I(d))=Δ(I)log d`, defines `P` as the pointwise supremum over all such
  systems, and proves (in the preprint) the two-error estimate
  `(1-α-β)(P(Y)-P(Z))≤(α+β)diam(S)log D_Y+Δ(S)log 3`. Corollary 1.2 gives
  the `n w(Y)-o(n)` weighted wire lower bound and the unit-equilateral
  `3n/2-o(n)` bit statement. Proof depends on its modular spectral flat
  Theorem 5.8 (every `d`) and two-error machinery (§6–15), and cites Euclidean
  Theorems 1.1 and 5.3. Lean docs 382 explicitly exclude general tensor
  bounds. **Not independently verified.**
- **Adelic comparison** (Dec 11, PDF dated Dec 9; 218 pp.):
  printed **Theorem A.1** (PDF p.6; LaTeX `\label{thm:Aprices}` with
  `\technicalsections`), over totally imaginary `K`. For each `λ>0` and place
  `v`, a translation-invariant distribution on `P_v`; `H` geometric;
  `P_v(T)≤H(T)+λ log F_v(T)` throughout support and
  `Σ_v n_v(E P_v(T)-H(T))≥0`. Exact checks performed: the displayed
  `diag(1,p^m)` finite-place example
  `P_v(T)=log(1+p^{-mλ})` from `soft_1(0,-mλ log p)`; gap
  `log(2/(1+p^{-mλ}))>0` strictly increasing in `m`; scalar product-formula
  bookkeeping `-λ log|c|_v` sums to `λ h_∞(c)`. The existence/inequality theorem
  and its 218-page proof are unverified; Lean docs 382 exclude the adelic Hodge
  comparison.
- **Simultaneous adelic comparison** (Dec 14; 162 pp.; Theorem 1.3 p.3):
  `H` over `\overline{Q}`, for each prime `p` a law on pairs `(v,P_1)` with
  `v|p`, `P_λ(T;x)=λ P_1(T;x/λ)`, `P_λ(T)≤H(T)` on the entire support
  simultaneously, and `Σ_p E[ H(T)-P_λ(T) ] ≤ λ h_∞(T)`. Reading check: the sum
  is over **finite rational primes `p`**; the archimedean place enters only
  through `h_∞(T)`. Otherwise the scalar equality
  (`H(c)=0`, `P_λ(c)=λ log|c|_v`, loss `-λ log|c|_v`, equality by product
  formula) would be sign-inconsistent at infinity. Exact finite-prime scalar
  vector checks pass (`c=2,6,12,360`). Proof cites Adelic Theorem A.1 and ERH
  preprint §4.3; Lean docs 385 excludes the main result. **Not independently
  verified.**

### V-8. MM `nine fourths` and tripod

Exact checks: `D_*(1,1,1)=3-1/3=8/3`; `6/(8/3)=9/4`; the rectangular decoder
inequality `c+(3/4)(a+b)≤c+a+b-ab/(a+b)` has exact difference
`(a-b)^2/(4(a+b))≥0` (checked for 5 rational positive pairs). Source status:
Theorem 1.1 (p.1), Corollaries 1.2/1.3 (p.2), Proposition 8.1 (p.30),
Theorem 7.1 (p.25), Theorem 12.1 (p.44). `D(1,1,1)=8/3` is derived
inside the proof of Theorem 7.1 under the contradiction `ω_F<9/4`, not as an
unconditional standalone equality. The lower-bound prose proof is unverified
(no independent public human check found in audited sources); the formal Lean
claim was separately audited by Toledo (per ledger) with explicit non-human
caveats; `MatrixExponent.lean` targets use `sorry`; docs 379 states the
pointwise `⌈n^{9/4}/2⌉` gate bound is unformalized.

---

## 5. Exact certificates in `results.json`

- `euclid_tensor_certificates`: for `d=2,3,4,5,25`, exact Gram matrices at all
  three parties for `U_d` and `D_d` equal `diag(d-1,2,…,2)`; exact normalized
  spectra; flattening row-support disjointness and rank `d` on all three
  cuts for `U_d,D_d,Y_d`; exact GL map `L=diag(u,r,…,r)` with
  `L^{-1}=diag(u/(d-1),r/2,…,r/2)`, `L·L^{-1}=1`,
  `D_d=L_A·Y_d`, `Y_d=L_A^{-1}·D_d`, `det(L)^2=(d-1)2^{d-1}>0`; exact scan
  `B(Y_d)=B(U_d)` over `2≤d≤64` yields only `{3}`, with all-`d` proof in notes.
- `border_degeneration_U2`: exact polynomial dictionary identity proving
  `U_2` is a Zariski limit of rank-2 differences.
- `restriction_lower_bounds`: exact `<0|_A U_d=Δ_{BC}(d-1)` for
  `d=2,3,4,5,25`; `wire_decompositions`: exact
  `U_d=T_BC+T_AC+T_AB`.
- `euclid_price_certificates`: exact formulas, table `d=2..30`, exact tail
  proof of `d≥25`, exact `d=2` and `d=3` intervals and comparisons, `d=25`
  integer certificate `15625>15552`.
- `flat_law_checks`: rational `(3,4,5)` triangle `W=6`; five rational
  direction checks of `width_T(u)=Σ max(0,<u,e_i>)=1/2 Σ|<u,e_i>|`; rational
  rectangle Minkowski additivity and homothety (12 exact rows).
- `atg_checks`: cut-rank vs spectrum rows; displayed bound comparisons at
  `d=2,3,4,5,24,25,26,30`; upper-bound algebraic form equivalence;
  Theorem 2.1 `ε=0,b=0` instantiation.
- `mm94_checks`: `D_*=8/3`, exponent `9/4`, decoder identity rows.
- `adelic_checks` / `simadelic_checks`: `diag(1,p^m)` soft formula and
  exact rational increasing-gap table (`p=2,λ=1,m=1..5`); prime-exponent
  vectors for scalar product formula and finite-prime loss equality; `Q(i)`
  `c=2` cancellation.

---

## 6. Source/ledger inconsistencies found (no math corrections)

1. **Ledger R17-S09 mislabels the Dec-11 Adelic theorem.** It says Dec-11
   LaTeX labels it "Theorem 1.1"/`thm:Aprices` and Dec-14 cites it as A.1.
   Direct fetch shows the Dec-11 PDF prints **Theorem A.1** (PDF p.6), and the
   LaTeX uses `\technicalsections` (`\thesection=\Alph{section}`) with
   `\label{thm:Aprices}`. No printed "Theorem 1.1" exists there; Dec-14's A.1
   citation is consistent with the Dec-11 PDF. (PDF anchor
   `nameddest=theorem.A.1` appears in `adelic_main.tex` line 1727.)
2. **Edition date vs title date.** Folder/release is Dec 11, 2026, but the
   Adelic PDF title page and `\date` print December 9, 2026 (same for ATG).
   Not mathematical.
3. **Ledger R17-S05 summary says "spectral flats unformalized" (imprecise).**
   The exact `lean/docs/379.md` text never uses the word "flat": it says Lean
   constructs prices for tensors at sites in Euclidean space of any finite
   dimension, proves the chart mean-width law under a jointly convex diagonal
   price hypothesis, and explicitly states only that the infinite-dimensional
   real Hilbert extension remains unformalized. The summary wording is thus
   imprecise rather than a claim refuted by 379; the Lean tree contains many
   `SpectralBooks` modules, while `SpectralFlatLaw.lean` takes
   `JointlyConvexDiagonal` as an argument.
4. **ATG "both rank d across every cut" is cut-rank-only.** Full labeled
   spectra differ for `d≠3`; ATG makes no spectrum-equality claim. Round-17's
   matched pair uses weighted `D_d`, not ATG's `Y_d`.
5. **MM94 abstract rounding.** Abstract says `n^{9/4}/2` gates; Theorem 1.1
   and Corollary 1.2 say `⌈n^{9/4}/2⌉` nonscalar gates. Wording only.
6. **Lean `SpectralFlatLaw.lean` takes `JointlyConvexDiagonal` as a
   hypothesis**; docs 379 says "with jointly convex diagonal prices", so the
   scope statement is consistent, but readers should not think joint convexity
   is proved in that file.

No mathematical erratum or withdrawal of the tensor-geometry preprints was
found; the Dec-10 Euclidean revision is citation/diversity-only with unchanged
numbering.

---

## 7. Residual risks and non-claims

- This lane does not verify the ~60-page Theorem 1.2 proof, the ~50-page ATG
  modular flat proof, or the 218/162-page adelic proofs; it records statements,
  dependencies, exact displayed algebra and honest conditional status.
- Theorem 1.1's existence statement is treated as an unverified preprint claim.
  All `d=2,3` and `d≥25` consequences are marked conditional or underdetermined
  accordingly. `d=25` is the threshold of the sufficient inequality only; the
  actual tensor-price threshold remains open.
- `P_E` is not claimed nonexistent; the verified negative is the absence of a
  canonical/source-unique spectral point with determined non-diagonal values.
- No quantum, SR, physics, priority, or completed-theory claim is made. The
  Euclidean/Bryant–Tupper diversity connection is recorded as source/ledger
  attribution context, not a novelty claim of this lane.
