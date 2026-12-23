# Round-17 Wave-9 audit lane `round17_tcsf_audit`

Owner: `round17-tcsf-audit` · round 17 · claim prefix `R17TCSFA-` ·
directory `experiments/round17_tcsf_audit/` · test file
`tests/test_round17_tcsf_audit.py`.

Commands:

```bash
python3 -m experiments.round17_tcsf_audit.run_all
python3 -m pytest -q tests/test_round17_tcsf_audit.py
```

Status labels in `claims.tsv`: `proved` (exact symbolic/certificate result
here), `independently reproduced` (primary theorem verified with exact
version/URL/theorem number), `conjectural`/`open` (unresolved).
Verdict ledger statuses in `data/results.json`: `confirmed`, `qualified`,
`refuted`, `open`. No priority over Kleinberg, Blasiak-Church-Cohn-Grochow-
Naslund-Sawin-Umans, Kleinberg-Sawin-Speyer, Pebody, Strassen,
Christandl-Vrana-Zuiddam or Elkin is claimed.

All arithmetic in `core.py`, `sections.py`, `data/results.json` and the test
file is exact (`int`, `fractions.Fraction`, GF(2) xor labels, exact integer
powers). No floating point, randomness, wall clock or sibling-lane import is
used; sibling lanes are read as committed text/JSON/TSV data only. Bounded
searches have declared node caps and certify finite facts only.

---

## 0. Short verdict

The claim under audit is **mathematically confirmed with qualifications**, and
one attribution must be corrected:

1. `T_trivial^{x n}` and `T_pauli^{x n}` have support
   `{(a,b,a+b,a+b) : a,b in F_2^{2n}}` and local dimension `4^n = 2^{2n}`
   (verified symbolically and exactly for `n=0,1,2`).
2. A monomial box `<r>_4 <=_M T^{x n}` is exactly a **tri-colored sum-free
   set** of size `r` in `F_2^{2n}` (Kleinberg Definition 1 / BCCGNU
   Definition 3.1); the duplicated fourth leg `C=D=a+b` imposes no extra
   constraint. The normalization is **`m = 2n`** (not `m=n`).
3. The exponential rate of the maximum size `M(m)` of a tri-colored sum-free
   set in `F_2^m` is `2^{H_2(1/3)} = 3/2^{2/3}` by Kleinberg's 2016
   characteristic-2 bounds (arXiv:1605.08416v1, Definitions 1-2, Theorems 1-2,
   Section 3). Therefore the exact **asymptotic monomial subrank in the
   displayed basis** is
   `Q_M~(T_trivial) = Q_M~(T_pauli) = 2^{2H_2(1/3)} = 9/2^{4/3} = (729/16)^{1/3}`.
4. The Pauli signs can be gauged away on the duplicated fourth leg for
   **every selected diagonal matching** (the `c_i` are distinct), so
   `Q_M(T_pauli^{x n}) = Q_M(T_trivial^{x n})` for every `n`.
5. Hence `2^{2H_2(1/3)} <= Q~(T) <= 4` for both tensors: the **lower bound**
   transfers from monomial to coherent subrank, but the **upper bound 4 is
   NOT implied by Kleinberg or tri-colored sum-free bounds**; it is the
   singleton flattening-rank/gauge spectral point bound, present in committed
   `R17OASUB-09`/`R17W8AUD-09` and independently re-derived here.
6. Exact arithmetic:
   `2^{2H_2(1/3)} = 9/2^{4/3} = (729/16)^{1/3} = 3.571652...`, with exact
   comparisons `> sqrt(6) > sqrt(5)`, `> 5/2`, `> 3`, `< 4` and exact rational
   bracket `3571652/10^6 < x < 3571653/10^6`.
7. **Open**: exact coherent `Q~(T_trivial)` and `Q~(T_pauli)` in
   `[3.571652...,4]`, their equality, and whether either equals `4`.

---

## 1. Primary literature verification (exact versions, URLs, theorem numbers, hashes)

Startup `web_search`/`fetch_content` was executed before any lane edit;
response ids are recorded in `data/results.json.startup_web_search`.

### 1.1 Kleinberg 2016 (characteristic 2) — the relevant source

- **Robert Kleinberg**, *A nearly tight upper bound on tri-colored sum-free
  sets in characteristic 2*, **arXiv:1605.08416v1 [math.CO]**, submitted
  **Thu, 26 May 2016 19:25:45 UTC** (only v1 in the submission history),
  URL <https://arxiv.org/abs/1605.08416>, PDF
  <https://arxiv.org/pdf/1605.08416v1>, arXiv-issued DOI
  `10.48550/arXiv.1605.08416`.
- No journal reference or publisher DOI was found in this search session:
  the source is an **unrefereed preprint**. The v1 PDF title page internally
  prints "September 10, 2018" while the arXiv v1 submission is 26 May 2016
  (metadata oddity recorded in D1; content matches arXiv v1).
- Verified statements (quoted text and quote SHA-256 in
  `data/results.json.sources`):
  - **Definition 1**: "A tri-colored sum-free set in an abelian group H is a
    collection `{(a_i,b_i,c_i)}_{i=1}^m` of ordered triples in `H^3` such that
    the equation `a_i+b_j+c_k=0` holds if and only if `i=j=k`."
  - **Definition 2**: "A perfectly matched sequence in an abelian group H is
    a sequence of ordered pairs `{(a_i,b_i)}_{i=1}^m` in `H^2` such that the
    equation `a_i+b_i = a_j+b_k` has no solutions with `j != k`. The set
    `T={a_i+b_i | i=1,...,m}` is called the target set of the perfectly
    matched sequence."
  - **Theorem 1**: "Let `L_n` denote the linear subspace of
    `F_p[x_1,...,x_n]` spanned by monomials ... `0 <= alpha_i < p`, and let
    `L_{n,d}` ... degree at most `d`. The target set of any perfectly matched
    sequence in `F_p^n` has at most `3 dim L_{n,d}` elements, where
    `d = floor((1/3)(p-1)n)`."
  - For `p=2`: `d=floor(n/3)` and
    `dim L_{n,d} = sum_{k=0}^{floor(n/3)} C(n,k) < 2 C(n,floor(n/3))`, so any
    tri-colored sum-free set in `F_2^n` has size `< 6 C(n,floor(n/3))`
    (abstract writes `<= 6 C(n,floor(n/3))`).
  - **Theorem 2 (Elkin, 2011)**: for sufficiently large `M`, `Z/MZ` has a
    subset of size `> log^{1/4}(M) * 2^{-sqrt(8 log M)} * M` with no three
    distinct elements in arithmetic progression (log base 2).
  - **Section 3 lower bound**: for `n` divisible by 3 the random construction
    gives `E|Z(w)| > C(n,n/3) * 2^{-sqrt(16n/3)} > C(n,n/3)^{1-o(1)}`; for
    `n` not divisible by 3, pad from `n'=3 floor(n/3)`. Abstract: "there exist
    tri-colored sum-free sets in `F_2^n` of size greater than
    `C(n,floor(n/3)) * 2^{-sqrt(16n/3)}` for all sufficiently large `n`."
- The lower-bound construction **recapitulates Fu-Kleinberg (2014)**
  arXiv:1308.1643 and uses **Elkin (2011)**. The word "matching" in the
  target claim refers to Definition 2 "perfectly matched sequence" and
  Theorems 1-2, not to graph matchings (D2).
- Fetched PDF-text extraction SHA-256:
  `28a168dde8a1442f06e102224e04bd527ed7b019f1944fcb2b909f3690290b7a`
  (ephemeral fetch artifact; URL/version recorded above).

### 1.2 Cross-checks (not the characteristic-2 source, but same base)

- **BCCGNU**: Blasiak, Church, Cohn, Grochow, Naslund, Sawin, Umans,
  *On cap sets and the group-theoretic approach to matrix multiplication*,
  **arXiv:1605.06702v4** (14 Jan 2017), **Discrete Analysis 2017:3, 27 pp**,
  DOI **10.19086/da.1245**, <https://arxiv.org/abs/1605.06702>.
  - **Definition 3.1**: tricolored sum-free set = 3-dimensional perfect
    matching `M subseteq S x T x U` with `s+t+u=0` exactly on `M`; this is
    equivalent to Kleinberg Definition 1 (distinctness is automatic).
  - **Theorem 4.14**: for `H ~= (Z/qZ)^n x G` with `q` a prime power, every
    tricolored sum-free set has cardinality `<= 3 |H| J(q)^n`.
  - **Equation (4.10)**: `J(s) = (1/s) inf_{0<x<1} ((1-x^s)/(1-x)) x^{-(s-1)/3}`;
    for `q=2`, `J(2) = e^{-delta} = 3/2^{5/3}` with
    `delta = log((2/3) 2^{2/3}) = 0.05663...`; therefore
    `2 J(2) = 3/2^{2/3} = 2^{H_2(1/3)}` and
    `3 |H| J(2)^n = 3 (2^{H_2(1/3)})^n`.
  - Extracted-text SHA-256:
    `1b11c47a054d874657976331661e487c8e35418d22bc8d196d7e01c2ed24bb0a`.
- **KSS18**: Kleinberg, Speyer, Sawin, *The growth rate of tri-colored
  sum-free sets*, **arXiv:1607.00047v3** (6 Jul 2018), **Discrete Analysis
  2018:12, 10 pp**, DOI **10.19086/da.3734**.
  - Abstract/Theorem 1/2: with
    `theta = min_{rho>0} (1+rho+...+rho^{q-1}) rho^{-(q-1)/3}`, every
    sum-free set in `C_q^n` has size `<= 3 theta^n` (Theorem 1, quoting BCCGNU
    Theorem 4.14) and for integer `q >= 2` there are sets of size
    `>= theta^n e^{-2 sqrt(2 log 2 log theta) n - O_q(log n)}` (Theorem 2,
    completed with Pebody).
  - For `q=2`: `theta = min_{rho>0}(1+rho) rho^{-1/3} = 3/2^{2/3}` by AM-GM
    (`x^3 + 1/2 + 1/2 >= 3 x / 2^{2/3}`, equality at `rho=1/2`), so
    `theta = 2^{H_2(1/3)}` and `theta^2 = 9/2^{4/3} = 2^{2H_2(1/3)}`.
  - Extracted-text SHA-256:
    `6d7985127225c921e5fffe2ba0f9a8452db29ed55bf86417f6c9b868988a743c`.
  - Author order differs between arXiv metadata (Kleinberg, Sawin, Speyer)
    and published PDF (Kleinberg, Speyer, Sawin); same three authors (D10).
- **Pebody18**: Luke Pebody, *Proof of a conjecture of Kleinberg-Sawin-Speyer*,
  **arXiv:1608.05740v3** (5 Jul 2018), **Discrete Analysis 2018:13, 7 pp**,
  DOI 10.19086/da.3733 (journal page/search). Used only as a cross-check of
  KSS Theorem 2; not needed for the characteristic-2 bounds.

### 1.3 Asymptotic monomial subrank vs `Q~` (primary definitions)

- **CVZ_GRAPH**: Christandl, Vrana, Zuiddam, *Asymptotic tensor rank of graph
  tensors: beyond matrix multiplication*, **arXiv:1609.07476v2** (10 Sep
  2019), *J. comput. complex.* **28 (2019) 57-111**, related DOI
  `10.1007/s00037-018-0172-8`.
  - **Definition 1.1.5**: monomial matrix = at most one nonzero entry in any
    row or column; monomial restriction `phi >=_M psi`.
  - **Definition 1.1.12**: `Q_M(phi)` = largest `s` with `T_s(k) <=_M phi`.
  - **Definition 1.1.15 / Proposition 1.1.16**:
    `q_M(phi) = lim_m (1/m) log_2 Q_M(phi^{x m})`.
  - **Proposition 1.1.20**: for any flattening `A phi`, `Q(phi) <= Q(A phi)`
    and asymptotically `q(phi) <= q(A phi) = log_2 rank(A phi) <= omega(phi)`.
  - **Remark 1.1.9**: CVZ_GRAPH notes that replacing monomial degeneration
    `D_M` by monomial restriction `>=_M` in the definition of `omega_M` is
    not known in general; nonetheless **Proposition 1.1.16** states
    `q_M(phi) = lim_m (1/m) log_2 Q_M(phi^{x m})` and **Proposition 1.1.17**
    gives the equivalent `sup` characterization in terms of `Q_M`. Our exact
    endpoint is for the restriction-based `Q_M~(T) = lim Q_M(T^{x n})^{1/n}`
    (the quantity in Proposition 1.1.16).
  - Extracted-text SHA-256:
    `63108fd0d1bc2a74d39da967d04157aa50e93a405d1521d7c971fba760d9f2c3`.
  - Caution: CVZ_GRAPH's graph tensor `T(G)` (2-colour edge variables) is
    **not** our additive group tensor `T(G_m)`; no graph-tensor theorem is
    applied to it (collision register).
- **CVZ_UNIV**: Christandl, Vrana, Zuiddam, *Universal points in the
  asymptotic spectrum of tensors*, **arXiv:1709.07851v3** (26 May 2018),
  *J. Amer. Math. Soc.* **36(1) (2023) 31-79**, DOI `10.1090/jams/996`.
  - Section 1.1: `Q(f)=max{s : <s> <= f}` and
    `Q~(f)=lim_n Q(f^{x n})^{1/n}`.
  - **Proposition 1.6** (citing Strassen 1988 Theorem 3.8):
    `Q~(a) = min_{xi} xi(a)`, `R~(a) = max_{xi} xi(a)`.
  - **Example 1.4** (citing Strassen 1988 Eq. (3.10)): gauge points
    `zeta_{(i)}(f) = dim V_i` are universal spectral points.
  - Extracted-text SHA-256:
    `846d0c6e74b7cda6e59ea8a1ef420eb2ac0d7dd72e5d4ff5bc9b76ea330edf37`.
- **STR88**: Strassen, *The asymptotic spectrum of tensors*, *J. Reine Angew.
  Math.* **384 (1988) 102-152**, DOI `10.1515/crll.1988.384.102`. Metadata
  verified on Strassen's publication page and search; full text not fetched
  (publisher HTTP 406). Theorem 3.8 and Eq. (3.10) are cited via CVZ (D11).

### 1.4 Collisions / mismatches flagged

- Two different 2016 Kleinberg papers: characteristic-2 single-author
  arXiv:1605.08416v1 versus Kleinberg-Sawin-Speyer arXiv:1607.00047v3
  (Discrete Analysis 2018:12) on `C_q^n`. The target claim needs the former.
- "Kleinberg's matching bounds": Kleinberg's term is "perfectly matched
  sequence" (Definition 2); the lower bound is Fu-Kleinberg 2014 + Elkin 2011.
- Committed `round17_oa_subrank` overloads `T(G_m)` for both the additive
  group of order `2^m` (search table) and `G_n=(F_2^2)^n` (claims/notes). Our
  bit convention: `T^{x n}` corresponds to `m = 2n` bits; rate is squared.

---

## 2. Re-derivation from scratch

### 2.1 Support code and normalization

`T_trivial = sum_{a,b in F_2^2} |a,b,a+b,a+b>`,
`T_pauli = sum_{a,b in F_2^2} (-1)^{a_1 b_2} |a,b,a+b,a+b>`. Bit convention:
`a = 2 a_1 + a_2`, `b = 2 b_1 + b_2`, addition is bitwise xor.

`T^{x n}` is the 4-party tensor with local dimension `4^n = 2^{2n}`. Grouping
the `n` copies gives labels `a=(a^(1),...,a^(n))`, `b=(b^(1),...,b^(n))` in
`(F_2^2)^n ~= F_2^{2n}`; addition is componentwise xor, so

    supp(T_trivial^{x n}) = supp(T_pauli^{x n}) = {(a,b,a+b,a+b) : a,b in F_2^{2n}}

and each support term occurs once. `T_trivial` coefficients are all `+1`;
`T_pauli` coefficient is `prod_{j=1}^n (-1)^{a_{j,1} b_{j,2}} in {+1,-1}`
(exact counts: n=1: 12 plus, 4 minus; n=2: 160 plus, 96 minus). For `n=0`,
`T^{x 0}` is the scalar unit on local dimensions `(1,1,1,1)` with support
`(0,0,0,0)`.

**Normalization:** F_2^m dimension `m` vs tensor power `n` is **`m = 2n`**
(because each tensor factor contributes two F_2^2 coordinates `a,b`, i.e. 4
bits, hence 2 bits per variable per factor; `a,b` each range over `2^{2n}`).
The alternative `m=n` is refuted: it would predict rate
`2^{H_2(1/3)} = 1.8899 < sqrt(6) = 2.4495`, already contradicted by the
certified n=2 box `<6>_4` (X5).

### 2.2 Exact tri-colored sum-free definition and equivalence to monomial boxes

**Definition (Kleinberg Def. 1 / BCCGNU Def. 3.1).** A tri-colored sum-free set
in an abelian group `H` is a set of ordered triples
`{(a_i,b_i,c_i)}_{i=1}^r` with `a_i+b_i+c_i=0` and
`a_i+b_j+c_k=0` iff `i=j=k`. Equivalently it is a 3-dimensional perfect
matching `M subseteq S x T x U` such that `s+t+u=0` for all `(s,t,u) in M` and
`s+t+u != 0` for all `(s,t,u) in (S x T x U)\M`. In characteristic 2,
`a+b+c=0` means `c=a+b`. The iff condition automatically implies the `a_i`
are pairwise distinct (if `a_i=a_j`, `i!=j`, then `a_j+b_i+c_i=0` is a
non-diagonal solution), and similarly for `b_i,c_i`.

**Box equivalence.** Let `T = T_trivial^{x n}` on local dimension `N=2^{2n}`.
A monomial local map `M_p` (at most one nonzero per row and column) sends each
basis vector `e_x` either to `0` or to a nonzero scalar multiple of `e_{f_p(x)}`,
with `f_p` injective on its domain. For `(M_1 tensor ... tensor M_4)T = <r>_4`
every output row `1..r` must be used on every leg, so `A_p = dom f_p` has size
`r` and `f_p: A_p -> {1..r}` is a bijection. Surviving support terms are
exactly those with all four coordinates in `A_1 x A_2 x A_3 x A_4`. Because
support has `coord_3 = coord_2 = a+b`:

- for each surviving term that maps to `|i,i,i,i>`, `f_1(a)=f_2(b)=f_3(c)=f_4(c)=i`;
- injectivity implies at most one term maps to each diagonal index; distinct
  terms map to distinct output coordinates, so no cancellation is possible;
- hence the inside support must consist of exactly `r` terms with distinct
  projections on every leg (a perfect matching), i.e.
  `A_3 = A_4 = {c_i}` and `f_3 = f_4` on the `c_i`.

Writing `A=A_1, B=A_2, C=A_3`, the inside support is
`{(a,b,a+b,a+b): a in A, b in B, a+b in C}`. It consists of exactly the `r`
matched triples iff `a_i+b_j = c_k` has no solution except `(i,j,k)=(i,i,i)`,
which is exactly the tri-colored sum-free condition. Conversely any
tri-colored sum-free set of size `r` defines such a monomial box; all
coefficients are `+-1` (units), and rescaling the last-leg basis vector at
each distinct `c_i` by the reciprocal coefficient gives `<r>_4` exactly.

Thus, for every `n`,

    Q_M(T_trivial^{x n}) = Q_M(T_pauli^{x n}) = M(2n),

where `M(m)` is the maximum size of a tri-colored sum-free set in `F_2^m`.

**Duplicated fourth coordinate.** Since `coord_3=coord_2=a+b`, a box on four
legs collapses exactly to the three-colour definition; the duplicate imposes
no extra constraint and, conversely, is what makes 4-leg boxes correspond to
3-colour sum-free sets. A box with extra off-diagonal terms cannot be
monomial-rescaled to `<r>_4`: monomial maps are injective per leg, so extra
terms map to nonzero off-diagonal coordinates and cannot cancel (explicit
n=1 witness `A=B=C=D={0,1}`, 4 inside terms for r=2). A finite exhaustive
check for n=1 (F_2^2) over r=1,2,3,4 confirms the bijection: TCS subsets and
valid boxes coincide (16=16, 48=48, 0=0, 0=0).

### 2.3 Pauli signs: gauge and qualifications

**Theorem (gauge on selected diagonals).** For any monomial box of size `r` in
`T_pauli^{x n}`, the selected terms have `c_i = a_i+b_i` pairwise distinct
(perfect matching). The duplicated fourth leg `D` therefore carries the `r`
distinct labels `c_i`. Rescaling the `D`-leg basis vector at label `c_i` by
`lambda_{c_i} = coeff_i^{-1} = +-1` multiplies each selected term's coefficient
by `lambda_{c_i}` and makes it `+1`; no other support term lies in the box.
Hence `<r>_4 <=_M T_pauli^{x n}` iff `<r>_4 <=_M T_trivial^{x n}`, and
`Q_M(T_pauli^{x n}) = Q_M(T_trivial^{x n})` for all `n`.

**Counterexample / qualifications.**
- Distinct labels are necessary for independent `D`-leg scaling. In F_2^2 the
  terms `(2,1,3)` (Pauli sign `-1`) and `(0,3,3)` (sign `+1`) have distinct
  `a` and distinct `b` but share `c=3`; any single scaling of label 3
  multiplies both signs equally and cannot make both `+1`. Such a selection is
  not a diagonal matching (so it never arises from a monomial box).
- The gauge is a **per-box** diagonal map on the fourth leg; it does **not**
  give a global local-GL equivalence of `T_pauli` and `T_trivial`, nor does it
  show that the coherent `Q~` values coincide or that the Pauli twist cannot
  help coherent cancellation. Those remain open.
- Coefficients are `+-1` (units in Q and C); if coefficients were zero or the
  field had characteristic 2, the sign statement would degenerate
  (`-1 = 1` in characteristic 2).

### 2.4 Kleinberg 2016 bounds and exact rate

Let `M(m) = max{|S| : S tri-colored sum-free in F_2^m}`.

- **Upper bound.** By Kleinberg Theorem 1 with `p=2`, `d=floor(m/3)`, and
  `dim L_{m,d} = sum_{k=0}^{floor(m/3)} C(m,k) < 2 C(m,floor(m/3))`,
  `|T| <= 3 dim L_{m,d} < 6 C(m,floor(m/3))`, and `|S| = |T| = m_set`.
  Therefore `M(m) <= 6 C(m,floor(m/3))`.
- **Lower bound.** Kleinberg Section 3 (Fu-Kleinberg 2014/Elkin 2011): for all
  sufficiently large `m` (proved for `3|m`, padded from `3 floor(m/3)`
  otherwise),
  `M(m) > C(m,floor(m/3)) * 2^{-sqrt(16m/3)}`.
- **Exact entropy squeeze.** For `0 <= k <= m`, with `0^0=1`,
  `C(m,k) k^k (m-k)^{m-k} <= m^m` and
  `(m+1) C(m,k) k^k (m-k)^{m-k} >= m^m`, i.e.
  `2^{m H_2(k/m)}/(m+1) <= C(m,k) <= 2^{m H_2(k/m)}` (elementary max-term
  binomial bound). Verified as exact integer inequalities for all `m <= 80`
  and all `k` (3321 pairs), and at `m=30,60` with exact powers `3^m/2^{2m/3}`.
  Since `floor(m/3)/m -> 1/3` and `H_2` is continuous,
  `C(m,floor(m/3))^{1/m} -> 2^{H_2(1/3)}`.
  Hence `limsup M(m)^{1/m} <= 2^{H_2(1/3)}` and
  `liminf M(m)^{1/m} >= 2^{H_2(1/3)}`, so

      lim_{m->inf} M(m)^{1/m} = 2^{H_2(1/3)} = 3/2^{2/3}.

- **Cross-check with BCCGNU/KSS.** For `q=2`, BCCGNU Theorem 4.14 gives
  `<= 3 |H| J(2)^m` with `|H|=2^m`, `J(2)=3/2^{5/3}`, so
  `3 (2 J(2))^m = 3 (3/2^{2/3})^m = 3 (2^{H_2(1/3)})^m`; KSS `theta` at `q=2`
  is `min_{rho>0}(1+rho) rho^{-1/3} = 3/2^{2/3} = 2^{H_2(1/3)}` (AM-GM:
  `x^3 + 1/2 + 1/2 >= 3 x / 2^{2/3}`). All three sources agree on the
  exponential base; Kleinberg gives the sharper characteristic-2 upper
  constant `6 C(m,floor(m/3))` and an unconditional lower bound.
- **Finite sanity checks.** `M(0..4) = 1, 1, 2, 2, 6` (capped exhaustive
  searches; see Section 3) all satisfy `6 C(m,floor(m/3))`
  (`6,6,6,18,24`). For m=2 (n=1) the bound is 6 vs actual 2; for m=4 (n=2)
  bound 24 vs actual 6. `6 C(m,floor(m/3)) < 2^m` first holds at m=5
  (30 < 32), then fails at m=6 (90 > 64) and holds for m>=7.

### 2.5 Exact asymptotic monomial subrank vs coherent `Q~`

From `Q_M(T^{x n}) = M(2n)` and the rate above,    Q_M~(T_trivial) = Q_M~(T_pauli) = lim_n M(2n)^{1/n}
                    = (2^{H_2(1/3)})^2 = 2^{2H_2(1/3)} = 9/2^{4/3}.

This is **exact for asymptotic monomial subrank in the displayed standard
product basis**. For `m=2n` not divisible by 3, pad a set from
`m'=3 floor(2n/3) >= 2n-2`; the exact binomial squeeze gives
`M(2n) >= 2^{(2n-2)H_2(1/3)} / ((2n+1) 2^{sqrt(32n/3)})`, whose nth root
still tends to `2^{2H_2(1/3)}`. Because monomial local matrices are linear,
`Q_M(T^{x n}) <= Q(T^{x n})`, so the lower bound transfers to coherent
subrank:

    Q~(T_trivial), Q~(T_pauli) >= 2^{2H_2(1/3)} = 3.571652...

The **upper bound `Q~ <= 4` is separate and not implied by Kleinberg**: for
any tensor power, flattening across a singleton party has rank `4^n` exactly
(rows indexed by `a in F_2^{2n}`; row `a` has support columns
`(b,a+b,a+b)` for all `b`, and distinct rows have disjoint column supports;
equivalently the gauge spectral point `zeta_(i)` has value 4 by CVZ Prop. 1.6
and Ex. 1.4, and CVZ_GRAPH Prop. 1.1.20 gives `Q(T^{x n}) <= rank(A T^{x n})`).
Hence `Q~ <= 4`. The committed Round-17 lanes already record this upper bound
(`R17OASUB-09`, `R17W8AUD-09`); it is independently re-derived here.

**Distinction.** `Q_M~ = 2^{2H_2(1/3)}` is proved exact. `Q~` is only known to
lie in `[2^{2H_2(1/3)}, 4] = [3.571652..., 4]`; its exact value, whether the
two tensors' coherent `Q~` values agree, and whether coherent non-monomial
maps beat the monomial rate are open. The monomial upper bound
`2^{2H_2(1/3)}` does **not** transfer to `Q~` (monomial restrictions are a
strict subset of linear restrictions); only the lower bound transfers.
This improves the committed Wave-8 lower bound `sqrt(6) = 2.449...` to
`3.571652...` for the **lower endpoint of the coherent `Q~` bracket**, and
gives the exact monomial subrank endpoint in the displayed basis.

### 2.6 Exact arithmetic

- `H_2(1/3) = -1/3 log_2(1/3) - 2/3 log_2(2/3) = log_2 3 - 2/3`.
- `2^{2H_2(1/3)} = 2^{2 log_2 3 - 4/3} = 9/2^{4/3} = (729/16)^{1/3}`.
- Exact comparisons via integer powers:
  - `x^3 = 729/16 = 45.5625`: `> 3^3 = 27` (729 > 432), `< 4^3 = 64`
    (729 < 1024), `> (5/2)^3 = 125/8` (729 > 250).
  - `x^6 = (729/16)^2 = 531441/256`: `> 5^3 = 125` (531441 > 32000),
    `> 6^3 = 216` (531441 > 55296), so `x > sqrt(5)` and `x > sqrt(6)`.
  - exact rational bracket: `3571652/10^6 < x < 3571653/10^6`
    (`16*3571652^3 = 728999775321797116928 < 729*10^18 = 729000000000000000000`;
    `16*3571653^3 = 729000387643472993232 > 729*10^18`).
  - The decimal `3.571652...` is truncated approximate; only the exact
    identities/comparisons/bracket are evidence.
- BCCGNU `J(2)=3/2^{5/3}`; `2 J(2) = 3/2^{2/3} = 2^{H_2(1/3)}`; cube check
  `(3/2^{2/3})^3 = 27/4 = 3^3/2^2`. `theta(2)^2 = (3/2^{2/3})^2 = 9/2^{4/3}`.

---

## 3. Exact finite certificates n=0,1,2 (capped search)

All tensor certificates use exact sparse rational elimination over Q; search
is exact bitmask DFS with cap 300000.

- **n=0**: support `{(0,0,0,0)}`, size 1, coefficients `+1`; profile all 1;
  box `<1>_4`; `M(0)=1`.
- **n=1** (local dim 4): support size 16; `T_trivial` 16 plus; `T_pauli` 12
  plus / 4 minus; exact profile in canonical mask order
  `[1,3,5,7,9,11,13]` = `[4,4,16,4,16,4,4]` for both; singleton flattening
  minimum rank 4; singleton Grams `4 I_4`; norm squared 16; `<2>_4` box
  (our witness triples `(0,0,0),(1,2,3)`, subsets `A={0,1}, B={0,2}, C=D={0,3}`)
  certified for both tensors; `M(2)=2` (r=2 has solutions, r=3 none; exhaustive
  nodes 13).
- **n=2** (local dim 16): support size 256; `T_trivial` 256 plus; `T_pauli`
  160 plus / 96 minus; exact profile `[16,16,256,16,256,16,16]` for both;
  min singleton rank 16; tensor square of n=1 equals n=2 for both tensors;
  `<6>_4` box certified for both tensors using our own search witness
  `(0,0,0),(1,2,3),(4,8,12),(6,11,13),(9,14,7),(10,15,5)` (subsets
  `A={0,1,4,6,9,10}, B={0,2,8,11,14,15}, C=D={0,3,5,7,12,13}`) and also the
  committed witness; Pauli coefficients on our witness are `+-1` and last-leg
  gauge gives exact unit coefficients. Exhaustive capped search: m=4 (F_2^4)
  r=6 has 10752 normalised solutions at 247537 nodes; r=7 has 0 solutions at
  247537 nodes; both exhaustive below cap 300000; subset monotonicity gives
  `M(4)=6`.
- **Other small maxima** (same search): `M(0)=1, M(1)=1, M(2)=2, M(3)=2,
  M(4)=6`; nodes for m=1,2,3 are 3,13,57.
- **n=1 box equivalence exhaustive**: r=1: 16 TCS subsets = 16 valid boxes;
  r=2: 48 = 48; r=3: 0 = 0; r=4: 0 = 0.
- **Counterexamples**: repeated-label Pauli gauge obstruction `(2,1,3)/(0,3,3)`
  (signs -1,+1, shared c=3, no single D-leg scaling); extra-terms box
  `A=B=C=D={0,1}` has 4 inside terms for r=2 and is not certified.

These finite certificates are consistent with the asymptotic formulas and do
not themselves prove any asymptotic statement; the asymptotic rate rests on
the cited Kleinberg theorems and the symbolic squeeze.

---

## 4. Verdict ledger (12 components)

| id | component | status |
|---|---|---|
| V1 | support `(a,b,a+b,a+b)`, `a,b in F_2^{2n}` | confirmed |
| V2 | tri-colored sum-free definition and equivalence to monomial boxes | confirmed |
| V3 | duplicated fourth coordinate no extra constraint, 4->3 collapse | confirmed |
| V4 | Kleinberg 2016 source/statements/constants | qualified (preprint only, PDF date oddity, "matching" wording, Fu-Kleinberg/Elkin attribution) |
| V5 | `lim M(m)^{1/m} = 2^{H_2(1/3)}` | confirmed |
| V6 | normalization `m=2n`, tensor-power rate `2^{2H_2(1/3)}` | confirmed (notation collision D5) |
| V7 | Pauli signs gauge on selected diagonals | qualified (distinct labels necessary; per-box; not coherent/global) |
| V8 | `2^{2H_2(1/3)} <= Q~(T)` for both tensors | confirmed |
| V9 | `Q~(T) <= 4` for both tensors | qualified (valid, but imported from flattening/gauge, not Kleinberg) |
| V10 | exact arithmetic `9/2^{4/3}=(729/16)^{1/3}=3.571652...` | confirmed (decimal approximate; exact bracket) |
| V11 | exact asymptotic monomial subrank in displayed basis | confirmed (basis-dependent; not coherent `Q~`) |
| V12 | exact coherent `Q~(T_trivial)`, `Q~(T_pauli)`, equality, attainment of 4 | open |

**Attempted overclaims refuted (X1-X5):** (X1) Kleinberg alone implies
`Q~ <= 4`; (X2) monomial upper bound transfers to coherent `Q~`; (X3) Pauli
gauge works without distinct duplicated-leg labels; (X4) boxes with extra
off-diagonal terms can be monomial-rescaled to `<r>_4`; (X5) normalization
`m=n`.

---

## 5. Discrepancy register (D1-D11), qualifications (Q1-Q9), open risks (R1-R8)

- **D1** Kleinberg arXiv:1605.08416v1 preprint only (only v1, no journal
  reference found, arXiv-issued DOI only); PDF internal date "September 10,
  2018" vs arXiv v1 26 May 2016. Unrefereed source.
- **D2** "matching bounds" wording: Kleinberg Definition 2 "perfectly matched
  sequence"; lower bound recapitulates Fu-Kleinberg 2014 + Elkin 2011; do not
  conflate with KSS18 or Pebody18.
- **D3** `Q~ <= 4` is not implied by Kleinberg; it is the singleton
  flattening-rank/gauge bound (CVZ Prop. 1.6/Ex. 1.4, CVZ_GRAPH Prop. 1.1.20;
  committed R17OASUB-09/R17W8AUD-09).
- **D4** Exact `2^{2H_2(1/3)}` is only the asymptotic monomial subrank in the
  displayed basis; coherent `Q~` remains in `[2^{2H_2(1/3)},4]`; monomial
  upper bound does not transfer to `Q~`.
- **D5** Committed `round17_oa_subrank` overloads `T(G_m)` for group order
  `2^m` and for `G_n=(F_2^2)^n`; our convention is `m=2n` for `T^{x n}`.
- **D6** Monomial subrank is basis-dependent; exact endpoint holds in the
  displayed standard basis only (Fourier/Hadamard support differs, committed
  R17OASUB-06).
- **D7** Pauli gauge is per selected diagonal matching on leg D (distinct
  `c_i`); repeated `c` labels obstruct common scaling; no global local-GL or
  coherent `Q~` invariance claimed.
- **D8** Decimal `3.571652...` is approximate; exact bracket
  `3571652/10^6 < x < 3571653/10^6` is the evidence.
- **D9** Kleinberg upper abstract `6 C(n,floor(n/3))` (body strict `<` via
  `dim L_{n,d} < 2 C`); lower bound > `C(n,floor(n/3)) 2^{-sqrt(16n/3)}` for
  all sufficiently large n (body proved for 3|n with padding note); explicit
  threshold not given.
- **D10** KSS18 author order differs between arXiv metadata and published PDF
  (same three authors); Pebody18 DOI from journal page/search.
- **D11** Strassen 1988 full text not fetched (publisher HTTP 406); metadata
  verified via publication page/search, Thm 3.8/Eq (3.10) cited via CVZ.

**Qualifications Q1-Q9:** finite certificates/caps finite only; monomial
endpoint basis-dependent; `Q~ <=4` imported; Pauli gauge per matching;
coefficients `+-1` units in Q/C; coherent equality of the two tensors open;
`M(4)=6` exhaustive only under declared normalization/cap; Kleinberg
lower-bound threshold not explicit; committed siblings read as data only.

**Open risks R1-R8:** exact coherent `Q~(T_trivial)`, `Q~(T_pauli)` in
`[3.571652...,4]`; coherent non-monomial maps may exceed monomial rate;
coherent `Q~` of the two tensors may differ; basis dependence; unrefereed
preprint source with internal date oddity; lower-bound threshold not explicit;
finite search caps; no priority claim.

**Open ledger:** exact coherent `Q~(T_trivial)` and `Q~(T_pauli)` in
`[2^{2H_2(1/3)},4]`; whether they are equal; whether coherent local maps beat
`2^{2H_2(1/3)}` (e.g. attain 4); exact lower-bound threshold; monomial
subrank in other bases; whether the Pauli cocycle affects coherent `Q~`.

---

## 6. Determinism, static audit, tests

`core.py`, `sections.py`, `run_all.py` import only stdlib and this package.
`data/results.json` is canonical sorted-key JSON with no float or complex
values and no rational-constructor text; the AST scan in
`data/results.json.no_substitution_audit` records imports, float/complex
literal absence and sibling-import absence. `manifest.json` records SHA-256
of `data/results.json`, its byte length, and SHA-256 of all owned source
files plus `tests/test_round17_tcsf_audit.py`. The test suite checks schema,
9-column claim schema and statuses, manifest hashes, deterministic rebuild,
exact recomputation of support/profiles/arithmetic/binomial bounds/gauge/
counterexamples/small searches, and all checks passing.
