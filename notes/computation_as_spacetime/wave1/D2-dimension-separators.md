# D2 — Intrinsic spatial/causal dimension: volume growth, separator profiles, and operational metrics

*Independent wave-1 report for Program D2. Evidence labels: **[P]** = read in primary source; **[S]** = verified in a secondary exposition that quotes the result; **[D]** = derived in this report (elementary, subject to independent audit); **[O]** = open/unverified.*

## 0. Orientation record (required by `DIRECTION.md`)

1. **Conceptual question.** What properties must a causal fabric possess for coherent, extended, generative computation to exist? This report asks the narrower geometric question: which intrinsic dimension notions can be defined from order, neighborhood, interval, separator, and operational data, when do they agree, and what can a fabric have without having a low spatial dimension?
2. **Alternatives/assumptions.** (i) Dimension is a primitive supplied parameter; (ii) it is recovered from a fixed graph metric; (iii) it is an intrinsic profile of growth/separators/order; (iv) it is an operational scaling exponent of communication/information access. We treat only (ii)–(iv), on abstract graphs and posets, with no assumed clock, metric, lattice, or dimension. Finite/infinite and bounded/unbounded-degree cases are kept separate.
3. **Advance / boundary / failure.** A conceptual advance would be a precise comparison of intrinsic dimension notions with agreement conditions and counterexamples. A boundary result is a fabric where reasonable notions diverge, or a proof that a familiar equivalence (e.g. low diameter ↔ low dimension) fails. Failure would be to mistake a theorem count, a single scalar, or a checklist of estimators for progress on the central question.
4. **Avoiding checklist progress.** The report is organized around whether “dimension” is one invariant of a fabric at all; divergence examples and stated hypotheses matter more than accumulating estimators.
5. **Unresolved.** No claim that computational generativity forces any particular dimension; the operational metrics here are derived from synchronous unconstrained-message graph models, not yet intrinsic to general causal fabrics.

---

## 1. Definitions

### 1.1 Graph/metric fabrics

Let $G=(V,E)$ be a simple connected graph with shortest-path metric $d_G$; it may be finite or infinite, and unless stated otherwise locally finite. Let
$$B(v,r)=\{u\in V: d_G(u,v)\le r\},\qquad S(v,r)=\{u:d_G(u,v)=r\}.$$

**Volume-growth dimensions.** For $r\to\infty$ define the pointwise lower and upper growth exponents
$$\underline{d}_{\mathrm{growth}}(v)=\liminf_{r\to\infty}\frac{\log|B(v,r)|}{\log r},\qquad
\overline{d}_{\mathrm{growth}}(v)=\limsup_{r\to\infty}\frac{\log|B(v,r)|}{\log r},$$
and the uniform (local-to-global) versions
$$\underline{d}_{\mathrm{VG}}(G)=\liminf_{r\to\infty}\frac{\log\inf_{v\in V}|B(v,r)|}{\log r},\qquad
\overline{d}_{\mathrm{VG}}(G)=\limsup_{r\to\infty}\frac{\log\sup_{v\in V}|B(v,r)|}{\log r}.$$
These separate pointwise behavior, worst/best local behavior at a scale, and asymptotic growth. They are *growth dimensions*; different conventions choose $\sup_v$ or $\inf_v$ and $\liminf$/$\limsup$ independently.

**Doubling dimension.** The doubling constant $\nu(X)$ of a metric space $(X,d)$ is the least $\nu$ such that every ball can be covered by $\nu$ balls of half its radius; $\dim_{\mathrm{dbl}}(X)=\log_2\nu(X)$. Covering subsets of diameter $2r$ by subsets of diameter $r$ changes the constant by at most a factor $2$ **[P: Gupta–Krauthgamer–Lee, FOCS 2003, §1.3, p. 3]**. The *Assouad dimension*
$$\dim_A(X)=\inf\Big\{s:\ \exists C<\infty,\ \forall x\in X,\ 0<r<R,\ N_r(B(x,R))\le C(R/r)^s\Big\}$$
is the uniform covering exponent over all locations and all scale ratios. Iterating the doubling definition gives $\dim_A\le \log_2\nu=\dim_{\mathrm{dbl}}$; conversely the definition at ratio $2$ gives $\dim_{\mathrm{dbl}}\le \dim_A+\log_2 C$. Thus for every doubling space $\dim_{\mathrm{dbl}}$ and $\dim_A$ agree up to an additive constant **[D, elementary]**.

**KR (counting) dimension.** Following Karger–Ruhl as reported by Gupta et al., let $K$ be least such that $|B(x,2r)|\le K|B(x,r)|$ for all $x,r$; $\dim_{\mathrm{KR}}=\log_2 K$. Gupta et al. prove
$\dim_{\mathrm{dbl}}\le 4\dim_{\mathrm{KR}}$ (Prop. 1.2), and note the converse fails: there are metrics with bounded Assouad dimension whose KR-dimension is $\Theta(\log|X|)$ (integer grid annulus plus the origin). This is a non-monotonicity under taking submetrics: the annulus alone has bounded KR-dimension, adding the origin destroys it **[P: Gupta et al., §1.3, p. 3]**.

**Asymptotic dimension.** Gromov's asymptotic dimension $\operatorname{asdim}X\le n$: for every $R>0$, $X$ admits a cover by $n+1$ families of uniformly bounded sets such that sets within each family are $R$-disjoint (equivalently, a uniformly bounded cover of multiplicity $\le n+1$ and Lebesgue number at least $R$). This is a coarse invariant, insensitive to bounded local details, and for a single finite metric space $\operatorname{asdim}=0$ (one cover set suffices). **All finite fabrics are therefore asymptotically 0-dimensional**; asdim only becomes informative for infinite fabrics or uniform families.

**Separator profiles.** For a finite graph $G$ with $n=|V(G)|$ and $\beta\in(1/2,1)$, let $s_G(\beta)$ be the least $|S|$ such that every component of $G\setminus S$ has at most $\beta n$ vertices. For a graph class $\mathcal C$, set $s_{\mathcal C}(n)=\max_{|V(H)|\le n,\,H\in\mathcal C} s_H(2/3)$. $\mathcal C$ has *strongly sublinear separators* if $s_{\mathcal C}(n)\le c n^{1-\delta}$ for some $c,\delta>0$. Related structural notions: treewidth; polynomial expansion via bounded-depth minors $\nabla_k$; and balanced separators in the sense of pairs $(A,B)$ with $A\cup B=V$ and no edges between $A\setminus B$ and $B\setminus A$ **[P: Dvořák–Norin, arXiv:1504.04821, §1, pp. 1–3]**.

### 1.2 Causal/poset fabrics

Let $(C,\prec)$ be a finite or locally finite poset (causal fabric). For $p\prec q$, the **order interval** is
$$I(p,q)=\{r\in C:\ p\prec r\prec q\},$$
with inclusive variants; local finiteness means all intervals are finite. For a finite causal set with $n$ elements and $R$ ordered pairs $e_i\prec e_j$, the **ordering fraction** is
$$r=\frac{2R}{n(n-1)}.$$
For a Poisson sprinkling of density $\rho_c$ into a $d$-dimensional Alexandrov interval $A_d[p,q]$ of volume $V$,
$$\frac{\langle R\rangle}{\langle n\rangle^2}
=\frac{\Gamma(d+1)\Gamma(d/2)}{4\Gamma(3d/2)}
\equiv f_0(d), \qquad \langle n\rangle=\rho_c V, \tag{MM}$$
with $r\approx 2f_0(d)$ in the large-$n$ limit. This is the Myrheim–Meyer estimator **[P: Surya, Living Rev. Relativ. 22 (2019), arXiv:1903.11544v2, §4.1, Eqs. (14), (17)–(18), pp. 27–28]**, based on Myrheim (1978) and Meyer (1988).

More generally, let $C_k$ be the number of $k$-element chains in $C$. For sprinklings,
$$\langle C_k\rangle=\rho_c^k\chi_k V^k,\qquad
\chi_k=\frac1k\left(\frac{\Gamma(d+1)}{2}\right)^{k-1}\frac{\Gamma(d/2)\Gamma(d)}{\Gamma(kd/2)\Gamma((k+1)d/2)}. \tag{k-chain}$$
Ratios $\langle C_k\rangle^{1/k}/\langle C_{k'}\rangle^{1/k'}$ depend only on $d$; this yields a family of order-invariant dimension estimators **[P: Surya §4.1, Eq. (19), pp. 29–30]**. The interval-abundance distribution $N_m^d$ (number of $m$-element order intervals) is another dimension-dependent order invariant, and is also used as a local flatness diagnostic **[P: Surya §4.7, Eq. (51), pp. 42–43; §4.1, p. 30]**.

**Longest-chain / proper-time estimator.** If $\ell(e_i,e_j)$ is the length (number of links) of a maximal chain from $e_i$ to $e_j$, Brightwell and Gregory showed that for sprinklings into a region of volume $V$:
$$\lim_{\rho_c\to\infty}\frac{\langle \ell(x,x')\rangle}{(\rho_c V(x,x'))^{1/d}}=m_d,\qquad
1.77\le m_d\le 2.62. \tag{BG}$$
Thus $\ell$ scales as $(\rho_c V)^{1/d}$, i.e. as $n^{1/d}$ for an interval containing $n$ elements **[P: Surya §4.3, Eqs. (21)–(22), pp. 31–32, quoting Brightwell–Gregory 1991]**. We define the **interval-growth dimension** of an interval $I(p,q)$ with $n=|I(p,q)|$ and longest-chain length $\ell(p,q)$ by the exponent $d_{\mathrm{int}}$ in $n\asymp \ell^{d_{\mathrm{int}}}$ (when such scaling exists); (BG) says $d_{\mathrm{int}}=d$ for manifold-like sprinklings.

**Order dimension (Dushnik–Miller).** The minimum number of linear orders whose intersection is the poset. A $2$-order is the intersection of two linear orders and corresponds to an embedding into a $2$-dimensional causal diamond; for $d=2$ the random $2$-order model and the $2$-dimensional sprinkling model agree asymptotically, which is special: a $d$-order for $d>2$ embeds into "light-cubes" rather than Minkowski lightcones **[P: Surya §6.4, pp. 63–65, quoting Brightwell–Henson–Surya 2008, El-Zahar–Sauer 1988, Winkler 1991]**. Order dimension is therefore not the same notion as causal/spacetime dimension in general.

### 1.3 Operational/neighborhood metrics

In the synchronous **LOCAL** model of distributed computation (Linial 1992): after $t$ rounds each processor knows the labeled subgraph induced by its radius-$t$ ball (plus all edges inside it), and no more; $O(\operatorname{diam}G)$ rounds trivially suffice to know the whole labeled graph **[P: Linial, SIAM J. Comput. 21(1), 1992, pp. 193–194]**. This yields operational parameters:
- $\tau_\varepsilon(G)=\min\{t:\ |B(v,t)|\ge \varepsilon n\ \forall v\}$ — rounds until every node's view contains an $\varepsilon$-fraction of the fabric;
- $\operatorname{diam}(G)$ — rounds to gather all labels;
- neighborhood indistinguishability lower bounds (Linial's $n$-cycle and tree theorems; see §4).

These metrics are *operational*: they are about information accessible in a given number of rounds under a specified communication model, not directly about a geometric dimension.

---

## 2. Agreement conditions and derived propositions

### 2.1 Doubling versus polynomial volume growth

**Proposition D2.1 (doubling bounds upper growth).** If $G$ has doubling constant $\nu$, then for every $v$ and $r\ge1$,
$$|B(v,r)|\le \nu^{\lceil\log_2(2r)\rceil}.$$
Hence $\overline d_{\mathrm{growth}}(v)\le\log_2\nu=\dim_{\mathrm{dbl}}$.

*Proof.* Apply Proposition 1.1 of Gupta et al. with $Y=V(G)$ (all pairwise distances $\ge 1$) and $t=r$: $|B(v,r)\cap Y|\le \nu^{\lceil\log_2(2t/r_0)\rceil}$ with $r_0=1$ **[P: Gupta et al., Prop. 1.1, p. 3]**. ∎

**Proposition D2.2 (uniform two-sided growth ⇔ bounded doubling, at exponent level).** Suppose there are $c,C>0$ and $d\ge0$ such that for every $v$ and every $r\ge1$,
$$c\,r^d\le |B(v,r)|\le C\,r^d. \tag{U2}$$
Then $G$ has doubling constant $\nu\le (C/c)5^d$; together with Prop. D2.1, $d\le\dim_{\mathrm{dbl}}\le d\log_2 5+\log_2(C/c)$. Thus uniform two-sided volume growth of exponent $d$ is equivalent, up to constants, to bounded doubling dimension of order $d$. Conversely, bounded doubling alone does not force a *lower* growth bound (it only gives an upper bound).

*Proof.* Take $Y\subseteq B(v,r)$ maximal with pairwise distances $>r/2$. Then the balls $B(y,r/4)$, $y\in Y$, are pairwise disjoint, each has $\ge c(r/4)^d$ vertices, and each is contained in $B(v,5r/4)$, which has $\le C(5r/4)^d$ vertices. Hence $|Y|\le (C/c)5^d$, and $B(v,r)$ is covered by the $(r/2)$-balls around $Y$. The lower bound on $\dim_{\mathrm{dbl}}$ follows from Prop. D2.1: $c r^d\le |B(v,r)|\le \nu^{\lceil\log_2(2r)\rceil}$, so letting $r\to\infty$ gives $d\le\log_2\nu$. ∎ **[D]**

**Condition failure.** Bounded doubling does not imply uniform lower growth (a star with $N$ leaves has $\dim_{\mathrm{dbl}}=\log_2N$ but for leaves $v$, $|B(v,r)|$ is constant for $r\ge2$; finite graphs also have growth exponent $0$). Polynomial growth does not imply bounded doubling: the spiked ray of §3.4 has growth exponent $3$ at every basepoint but infinite doubling dimension.

### 2.2 Bounded doubling plus bounded degree forces strongly sublinear separators

**Proposition D2.3.** Let $G$ have maximum degree $\Delta<\infty$ and doubling constant $\nu<\infty$. Then $G$ has polynomial expansion with exponent $d=\log_2\nu$: for every $r$-minor $H$ of $G$,
$$\frac{|E(H)|}{|V(H)|}\le \frac{\Delta}{2}\cdot O_\nu\!\left(r^{d}\right).$$
Consequently, by Dvořák–Norin Corollary 2, there are $c\ge1$ and $\delta=1/(4d+3)$ such that every subgraph $H$ of $G$ has a balanced separator of order at most $c|V(H)|^{1-\delta}$. In particular, bounded-degree graphs of bounded doubling dimension have strongly sublinear separators, quantitatively $O(n^{1-1/(4\log_2\nu+3)})$.

*Proof sketch.* Prop. D2.1 gives $|B(v,t)|\le\nu^{\lceil\log_2(2t)\rceil}\le\nu(2t)^d$ for $t\ge1$. In a $k$-minor, each contracted branch set has radius $\le k$ and hence at most $C_\nu k^d$ vertices; with max degree $\Delta$, it meets at most $\Delta C_\nu k^d$ edges. Since each edge of the minor is represented by a distinct edge of $G$ incident to a branch set, $|E(H)|\le \tfrac12|V(H)|\Delta C_\nu k^d$. Thus $\nabla_k(G)\le f(k)=O(k^d)$. Dvořák–Norin Corollary 2 then gives $c\cdot(1-\delta)$-separators with $\delta=1/(4d+3)$ **[P: Dvořák–Norin, Cor. 2, p. 3; Theorem 1, p. 2; Lemma 6, p. 4]**. ∎ **[D, synthesis]**

This is an *agreement result*: under bounded degree and bounded doubling, the local growth dimension controls the separator profile qualitatively. The exponent is not tight: for the $d$-dimensional grid the true balanced separator order is $\Theta(n^{(d-1)/d})$ (hyperplane separator gives the upper bound; the discrete grid isoperimetric inequality gives the lower bound), whereas Prop. D2.3 gives only $n^{1-1/(4d+3)}$.

### 2.3 Full agreement on $\mathbb Z^d$ (and periodic lattices)

For the $\mathbb Z^d$ grid with the graph metric, $d\ge1$:
- volume growth: $|B(v,r)|=\Theta_d(r^d)$ uniformly in $v$, so $\underline d_{\mathrm{VG}}=\overline d_{\mathrm{VG}}=d$;
- doubling/Assouad dimension: $\dim_{\mathrm{dbl}}=\Theta(d)$, $\dim_A=\Theta(d)$ (for fixed $d$; the constants depend on the norm);
- asymptotic dimension: $\operatorname{asdim}\mathbb Z^d=d$ (standard coarse-geometric fact; elementary lower bound via a $d$-dimensional cube packing and upper bound by covering by unit cubes);
- separators: $s_{\mathbb Z^d}(n)=\Theta(n^{(d-1)/d})$;
- operational profile: a radius-$t$ ball contains $\Theta_d(t^d)$ vertices, and the diameter of an $n$-vertex box is $\Theta(n^{1/d})$; hence $\tau_\varepsilon=\Theta((\varepsilon n)^{1/d})$.

So all five families of notions agree on periodic Euclidean fabrics. This is a *specialization*, not a premise of the program.

### 2.4 Agreement of causal estimators in the manifold-like regime

In a Poisson sprinkling into a $d$-dimensional Alexandrov interval, as $\rho_c\to\infty$, the Myrheim–Meyer estimator (MM), the $k$-chain ratio estimators (k-chain), the interval abundance $N_m^d$, and the longest-chain scaling (BG) all converge to the same $d$ (after ensemble averaging) **[P: Surya §4.1, pp. 27–30; §4.3, pp. 31–32; §4.7, pp. 42–43]**. Two caveats from the primary review:
- fluctuations of $\langle R\rangle$ and $\ell$ are large in a single realization; Surya notes the right dimension is obtained by averaging over the ensemble, not from one realization **[P: Surya §4.1, p. 28; §4.3, p. 32]**;
- estimators are scale-dependent. Abajian–Carlip (as reported by Surya) found the Myrheim–Meyer dimension at small interval sizes drops to $\approx 2$ for $d=3,4,5$, and spectral dimension likewise runs with scale **[P: Surya §4.1, p. 28; §5.4, p. 52]**. Local interval abundance is used precisely to check local flatness rather than assuming a global dimension **[P: Surya §4.7, pp. 42–43]**.

Thus causal dimension estimators agree only under (i) manifold-likeness, (ii) large intervals/ensemble averaging, and (iii) a stated scale window and estimator family.

---

## 3. Divergence constructions

### 3.1 Finite star $K_{1,N}$
Diameter $2$. $|B(o,1)|=N+1$; a ball of radius $2$ around the center is the whole graph, and covering it by radius-$1$ balls: the leaves are pairwise at distance $2$, and each radius-$1$ ball centered at a leaf covers only that leaf and the center, so at least $N$ balls are needed. Hence $\dim_{\mathrm{dbl}}=\log_2 N$ (and $\dim_A=\log_2N+O(1)$). Yet diameter is $2$, and as a finite space $\operatorname{asdim}=0$ and asymptotic growth exponent $0$. **Low diameter does not bound local dimension.** A finite fabric also shows that asymptotic growth dimensions and asdim trivialize when defined on a single fixed finite graph.

### 3.2 Bounded-degree expander families
Let $\{G_n\}$ be $3$-regular $(n,3,c)$-expanders: for every $W\subseteq V$ with $|W|\le n/2$, $|N(W)|\ge c|W|$ **[P: Alon, *Tools from Higher Algebra*, §3, p. 4]**. Then while $|B(v,r)|\le n/2$,
$$|B(v,r+1)|\ge |B(v,r)|+|N(B(v,r))|\ge (1+c)|B(v,r)|,$$
so $|B(v,r)|\ge (1+c)^r$ until it reaches $n/2$ (exponential volume growth). Diameter is $O(\log n)$: explicit Ramanujan graphs achieve $\operatorname{diam}\le 2\log_p n+O(1)$ **[P: Alon, Theorem 3.5, p. 8]**. Separators are linear: a $3$-regular $\alpha$-expander has $\operatorname{tw}(H)\ge \frac{\alpha}{3(1+\alpha)}n-1$ **[P: Dvořák–Norin, Cor. 7, p. 4]**, and Dvořák–Norin note that $3$-regular expanders "do not have sublinear separators" **[P: §1, p. 2]**. Doubling dimension is $\Omega(\log n)$: if it were bounded by $\nu$, Prop. D2.1 would give $|B(v,r)|\le\nu^{\lceil\log_2(2r)\rceil}$, i.e. only polylogarithmic in $n$ at $r=\Theta(\log n)$, contradicting $(1+c)^r$ exponential growth for $r=c'\log n$ with $c'$ large enough (this argument requires $|B(v,r)|\le n/2$ at that radius, which holds for $r$ small enough; choose a fixed large constant $c'$ so that $(1+c)^{c'\log n}>n^{1/2}$ and $r=c'\log n$ is below the half-size scale for large $n$). Each finite $G_n$ has $\operatorname{asdim}=0$, but the uniform family behaves like diameter $O(\log n)$ with no low-dimensional spatial structure. **Fast global communication (logarithmic diameter) is not evidence of low spatial dimension; it is evidence of expansion.**

### 3.3 Infinite binary tree
Every ball of radius $2r$ around a vertex contains $\Theta(2^{2r})$ vertices; a ball of radius $r$ contains $\Theta(2^r)$, so covering requires $\Omega(2^r)$ balls, hence $\dim_{\mathrm{dbl}}=\infty$ and volume growth exponent $=\infty$. Yet:
- every tree has a $2/3$-separator of size $1$ (remove a centroid vertex; see Erickson notes p. 1: "any binary tree has a $2/3$-separator consisting of a single vertex") **[S: Erickson, *Computational Topology*, §10, p. 1]**;
- $\operatorname{asdim}=1$: for every $R>0$, cover the tree by the sets $C_v$ consisting of vertices whose closest ancestor at distance a multiple of $2R$ is $v$, grouped by parity of the depth multiple; each family is $R$-disjoint and every set has diameter $\le4R$ **[D, elementary cover argument; standard fact that trees have asdim ≤1]**.

Thus low separator size and $\operatorname{asdim}=1$ coexist with exponential local growth and infinite doubling dimension.

### 3.4 Spiked ray $T_{\mathrm{spike}}$ (infinite, locally finite, tree)
Construct a ray $v_0-v_1-v_2-\cdots$; at each $v_k$ attach $k$ pairwise disjoint paths ("spikes") of length $k$. Every vertex has finite degree ($\deg(v_k)=k+2$), so the graph is locally finite, connected, countable, and is a tree.

- **Volume growth exponent is $3$ at every basepoint.** For a fixed basepoint $x$, $|B(x,R)|$ includes, for each $k$ within $O(R)$ of $x$'s position, $\Theta(k\min(k,R))$ vertices from the spikes at $v_k$ plus $O(R)$ on the ray. Summing $k(R-k)$ over $k\le R$ gives $\Theta(R^3)$, and the divergent upper tail is bounded by $\sum_{|k-m|\le R} k(R-|k-m|)\le \Theta(R^3)$. Hence for every $x$, $\underline d_{\mathrm{growth}}(x)=\overline d_{\mathrm{growth}}(x)=3$ (and $\underline d_{\mathrm{VG}}=\overline d_{\mathrm{VG}}=3$).
- **Doubling dimension is infinite.** Consider $B(v_r,r)$, which contains all $r$ spike endpoints attached at $v_r$ (each spike has length $r$). Any two such endpoints are at distance $2r$, so no ball of radius $r/2$ can contain two of them. A cover of $B(v_r,r)$ by radius-$r/2$ balls needs at least $r$ balls: doubling constant $\ge r\to\infty$.
- **Separators and asymptotics are small.** As a tree it has $1$-vertex balanced separators (for finite subgraphs) and $\operatorname{asdim}=1$ (same cover argument as §3.3).

This single fabric separates: volume-growth dimension $=3$, doubling/Assouad dimension $=\infty$, asymptotic dimension $=1$, separator dimension $=0$ (order $O(1)$), treewidth $1$. It is a direct counterexample to any claim that finite polynomial volume growth implies finite local dimension, or that low asymptotic dimension/separators imply finite volume-growth dimension **[D]**.

### 3.5 A finite causal poset family where order estimators diverge: Kleitman–Rothschild posets
Kleitman–Rothschild (KR) posets dominate the sample space $\Omega_n$ of all $n$-element posets: asymptotically almost all posets are KR, with $\sim 2^{n^2/4}$ such posets **[P: Surya §3.1, p. 20, quoting Kleitman–Rothschild 1975]**. A KR poset has three layers: roughly $n/4$ bottom, $n/2$ middle, $n/4$ top elements; each bottom element is related to roughly half of the middle layer, and each top element is related to roughly half of the middle layer.

- **Ordering-fraction/Myrheim–Meyer estimator is finite.** The bottom–middle relations contribute $\approx(n/4)(n/2)(1/2)=n^2/16$, and similarly the middle–top relations contribute $n^2/16$; the Total $R$ is at most all cross-layer pairs $n^2/8+n^2/16=3n^2/16$. Thus $R/n^2\in[1/8,\,3/16]$ approximately. Since $f_0(2)=1/4$ and $f_0(3)\approx0.114$, any Myrheim–Meyer-type inversion $f_0(d)=R/n^2$ (Eq. (MM)) on this family returns a finite dimension in $(2,3)$.
- **Longest-chain estimator diverges.** Every chain has at most $3$ elements, so the longest-chain length is bounded ($\ell\le2$ links) while $n\to\infty$. The scaling $\ell\asymp n^{1/d}$ of (BG) can then hold only with $d_{\mathrm{eff}}\to\infty$: $\log n/\log\ell\to\infty$.

Thus two order-invariant dimension notions applied to the same finite poset family give incompatible answers: a relation-counting (global density) notion returns $d\in(2,3)$, while a proper-time/chain-length notion returns $d=\infty$. This is a concrete instance of the general warning that different dimension estimators need not agree outside the manifold-like regime, and a reminder that "most posets are KR" is precisely a statement about how the dominant finite combinatorics does not look like any finite-dimensional continuum **[D, using the structural description in P: Surya §3.1 and Eqs. (18), (21)]**.

### 3.6 Annulus plus origin: bounded Assouad, unbounded KR
Gupta et al. give a finite example in the integer grid of $\mathbb Z^2$: take the origin together with the annulus $\{x: n/2<\|x\|_2\le n\}$. As a subset of Euclidean $\mathbb R^2$, it has bounded Assouad/doubling dimension (independent of $n$); but its KR-dimension is $\Theta(\log n)$ (near the origin a factor-2 ball jump adds the whole annulus). The annulus alone has bounded KR-dimension; adding the single origin breaks it **[P: Gupta et al., §1.3, p. 3]**. This shows that counting-measure doubling and geometric doubling can diverge, and that KR dimension is not stable under adding one point or taking submetrics.

---

## 4. Low diameter is not spatial dimension; operational/information flow

### 4.1 The degree–diameter constraint
For a graph of maximum degree $\Delta\ge2$ and diameter $D$, the ball of radius $i$ around a vertex has at most $\Delta(\Delta-1)^{i-1}$ vertices for $i\ge1$, so
$$n\le 1+\Delta\sum_{i=0}^{D-1}(\Delta-1)^i
=1+\Delta\frac{(\Delta-1)^D-1}{\Delta-2}.$$
This is the same ball-counting inequality Alon uses for girth **[P: Alon §2, p. 4]** and is the Moore bound. For fixed $\Delta$, $D\ge\Omega(\log_\Delta n)$: small diameter at bounded degree is **exponential expansion**, not low dimension. Conversely, the path $P_n$ has dimension $1$ and diameter $n-1$; the cycle $C_n$ has dimension $1$ and diameter $n/2$. Diameter alone does not determine a spatial dimension; it constrains the relation between degree and volume growth.

### 4.2 Operational neighborhood profiles
Combining Linial's model with the growth dimensions:
- For $\mathbb Z^d$ boxes of $n$ vertices, $\tau_\varepsilon(G)=\Theta((\varepsilon n)^{1/d})$: an operational exponent $1/d$ that matches the inverse spatial dimension.
- For $3$-regular expander families, $\tau_\varepsilon(G)=O(\log n)$ even though the family has no low-dimensional spatial structure and has linear separators (§3.2).
- For the infinite binary tree, $\tau_\varepsilon$ is irrelevant (no finite $n$), but radius-$r$ views grow as $2^r$; this is exponential local information, not polynomial spatial volume.

Linial's lower bounds show operational limits that are not captured by diameter or dimension alone:
- **Theorem 2.1:** any synchronous distributed algorithm finding a maximal independent set or $3$-coloring a labeled $n$-cycle needs time at least $\frac12(\log^* n-3)$ (randomization does not help) **[P: Linial pp. 195–196, Cor. 2.1]**;
- **Theorem 2.2:** $2$-coloring a labeled $2n$-cycle requires $n-1$ rounds **[P: Linial p. 196]**;
- **Theorem 3.1:** coloring the rooted $d$-regular tree of radius $r$ in time $\le2r/3$ needs $\Omega(\sqrt d)$ colors **[P: Linial p. 198]**.

These are symmetry/indistinguishability limits: the $t$-round view is the labeled $t$-ball, and when different global inputs induce isomorphic local views no algorithm can distinguish them. The operational profile is therefore a function of the entire local labeled neighborhood structure, not merely of a dimension scalar.

### 4.3 Separators and information flow: a model-dependent link
In a bounded-bandwidth model where each edge can carry $B$ bits per round, a balanced separator $S$ of size $s$ limits information flow between the two sides to at most $sB$ bits per round, so small-separator fabrics impose communication bottlenecks. In Linial's LOCAL model, messages are unrestricted in size, and this cut-capacity argument does not apply; the only limitation is causal radius ($t$ rounds $\leftrightarrow$ $t$-ball) **[P: Linial p. 193]**. We record this distinction as a hypothesis for Program D: separator profiles are candidates for intrinsic information-flow bottlenecks only after specifying a bandwidth/communication model; this report does not prove a quantitative separator–communication theorem.

---

## 5. Causal versus spatial dimension, and scale dependence

1. **Spacetime dimension vs spatial dimension.** A sprinkling into $d$-dimensional Minkowski spacetime has causal/interval dimension $d$ (Eqs. (MM), (BG)), but the intrinsic spatial slice dimension is $d-1$ (a Cauchy antichain in $\mathbb M^d$). The order relation determines the conformal geometry (HKMM theorem) and the poset of a future- and past-distinguishing spacetime contains its dimension **[P: Surya §2, pp. 8–9, citing HKMM and Parrikar–Surya 2011]**; nevertheless, the *covariant* dimension recovered from the order is spacetime dimension $d$, not spatial dimension. One must state which dimension is being estimated.
2. **Causal interval growth vs graph ball growth.** Order intervals are diamonds; in $\mathbb M^d$ their volume grows as proper time$^d$ ($|I|\sim\tau^d$), whereas spatial balls grow as radius$^{d-1}$. The causal analogue of volume-growth dimension is therefore the interval-growth dimension $d_{\mathrm{int}}$ of §1.2, not the volume growth of the Hasse diagram's graph metric. The Hasse diagram (links) has a local degree determined by the sprinkling density and is not the right carrier of the continuum dimension; it is the order relation that encodes the light-cone geometry.
3. **Order dimension vs causal dimension.** For $d=2$, order dimension $2$ coincides with the continuum dimension, but for $d>2$ $d$-orders correspond to "light-cubes", not Minkowski lightcones **[P: Surya §6.4, pp. 63–65]**. A chain poset has order dimension $1$ but is a $1+0$-dimensional causal order, not a $1+1$ spacetime; an antichain has order dimension $2$ but no causal relations at all. Order dimension is a useful combinatorial invariant but not an interchangeable notion of causal dimension.
4. **Local vs global/scale dependence.** The Assouad/doubling dimension is a uniform local covering invariant; asymptotic growth and asdim are global/at-infinity invariants; the spiked ray (§3.4) has global growth exponent $3$ at every point but infinite local doubling dimension, and the binary tree (§3.3) has global asdim $1$ but infinite local dimension. In causal sets, interval abundance is explicitly a local diagnostic while ordering fraction is global; measured dimension can vary with interval size (dimensional reduction at small volumes) **[P: Surya §4.1 p. 28, §4.7 pp. 42–43, §5.4 p. 52]**. Any claim of an "intrinsic dimension" of a finite or non-homogeneous fabric must specify the scale window, the basepoint/quantifier, and the estimator family.

---

## 6. Synthesis for the central question (hypotheses, not conclusions)

For coherent, extended, generative computation, a fabric plausibly needs both:
- **local volume** sufficient for persistent, composable substructures and for different organizations to coexist with distinct neighborhoods (a lower bound on local ball/interval growth), and
- **connectivity and repair/recombination capacity** sufficient for signals, resources, and influences to reach where needed (an upper bound on operational separation, not necessarily $O(\log n)$ diameter).

The results here do not show that generativity forces any one dimension value. They do show that "low diameter" (fast communication) and "low spatial dimension" are independent, and that separator profiles, local growth, and order-interval growth can each be finite while the others are infinite or trivial. A defensible next step is to ask which of these profiles is invariant under the computational equivalences and interventions relevant to persistent organization, rather than to install a single dimension scalar. This paragraph is **[O]**.

---

## 7. Limitations and residual risks

- **Timeboxed search.** Several leads (Laakso space Hausdorff–Assouad gap; Gromov 1993; Dranishnikov survey; Miller–Širáň degree–diameter survey; anonymous-network topology recognition; CONGEST / bounded-bandwidth models) were located but not read in full; no substantive claim in §§1–5 rests on them. The Laakso gap is therefore not used.
- **Primary-source access gaps.** The Lipton–Tarjan paper is a scanned PDF with no extractable text; its theorem statement is quoted from Erickson's lecture notes **[S]** (which also gives the exact citation and the $\sqrt{8n}$ bound). The original theorem number/page was not read. Alon's survey gives the expander definition and Ramanujan-graph diameter bound; the exponential-ball-growth consequence is an elementary derivation **[D]** from that definition.
- **Derived results need independent audit.** Props. D2.1–D2.3, the spiked-ray example, the KR-poset estimator bounds, and the tree asdim cover argument are elementary but original to this report; they have not been formalized or independently checked.
- **Model dependence of operational metrics.** §4 uses Linial's LOCAL model (synchronous, unbounded message size). No claim is made for asynchronous, anonymous, or bounded-bandwidth fabrics; these are exactly the regimes where intrinsic operational dimension may need different definitions.
- **No novelty claim.** The literature connections are standard; the synthesis and constructions are offered as a working map, not as a novelty claim.

---

## References and evidence trail

- **[P1]** S. Surya, "The causal set approach to quantum gravity," *Living Reviews in Relativity* 22 (2019), arXiv:1903.11544v2, DOI 10.1007/s41114-019-0023-1. Read: §3.1 p. 20 (KR posets); §4.1 pp. 27–30, Eqs. (14), (17)–(19) (Myrheim–Meyer, $k$-chains, fluctuations/dimensional reduction); §4.3 pp. 31–32, Eqs. (21)–(22) (longest-chain scaling); §4.7 pp. 42–43, Eq. (51) (interval abundance); §5.4 p. 52 (spectral dimension); §6.4 pp. 63–65, Eq. (89) (2-orders and order dimension). URL: https://arxiv.org/abs/1903.11544
- **[P2]** A. Gupta, R. Krauthgamer, J. R. Lee, "Bounded geometries, fractals, and low-distortion embeddings," FOCS 2003, pp. 1–11. Read: Abstract and §1.3 pp. 1–3; Prop. 1.1 (net-ball counting) and Prop. 1.2 (doubling vs KR), annulus example, local density. URL: https://cs.nyu.edu/~anupamg/papers/focs03b.pdf
- **[P3]** Z. Dvořák, S. Norin, "Strongly sublinear separators and polynomial expansion," arXiv:1504.04821 (2015), 9 pp. Read: §1 pp. 1–3 (definitions, Theorem 1, Corollary 2, Theorem 3, Corollary 4, expander remark p. 2); §2 p. 4 (Lemma 6, Corollary 7). URL: https://arxiv.org/abs/1504.04821
- **[P4]** N. Linial, "Locality in distributed graph algorithms," *SIAM J. Comput.* 21(1) (1992) 193–201. Read: pp. 193–194 (model: $t$ rounds ↔ labeled $t$-ball; $O(\mathrm{diam})$ upper bound), Theorem 2.1 pp. 195–196, Theorem 2.2 p. 196, Prop. 2.3 p. 197, Theorem 3.1 p. 198, Theorem 4.2 p. 200. URL: https://courses.csail.mit.edu/6.852/08/papers/Linial.pdf
- **[P5]** N. Alon, "Tools from Higher Algebra" (Handbook of Combinatorics chapter; PDF pp. 1–42). Read: §2 p. 2/printed p. 4 (ball-counting/girth inequality), §3 pp. 4–8 (expander definition, Theorems 3.1–3.2, Ramanujan-graph Theorem 3.5 with diameter/girth bounds). URL: https://web.math.princeton.edu/~nalon/PDFS/tools1.pdf
- **[S1]** J. Erickson, *Computational Topology*, Chapter 10 "Graph Separators," pp. 1–7. Read: p. 1 (definition of $\beta$-separator; path/tree separators; Planar Separator Theorem statement with $\sqrt{8n}$ attributed to Lipton–Tarjan [11]); p. 6 reference [11]: R. J. Lipton, R. E. Tarjan, "A separator theorem for planar graphs," *SIAM J. Applied Math.* 36(2):177–189, 1979. URL: https://www.cs.cornell.edu/courses/cs6822/2011fa/papers/separators.pdf
- **[L]** Lipton–Tarjan primary record: *SIAM J. Applied Math.* 36(2) (1979) 177–189, DOI 10.1137/0136016. Scanned PDF; theorem statement cross-checked only via [S1] and search snippets (not independently read in the original).
- **Secondary pointers not used for load-bearing claims:** J. Myrheim, "Statistical Geometry," CERN-TH-2538 (1978); D. Meyer, "The Dimension of Causal Sets," PhD thesis, MIT (1989); G. Brightwell, R. Gregory, *Phys. Rev. Lett.* 66 (1991) 260–263; G. Brightwell, J. Henson, S. Surya, *Class. Quantum Grav.* 25 (2008) 105025; M. H. El-Zahar, N. W. Sauer, *Order* 5 (1988) 239; P. Winkler, *Order* 7 (1991) 329; M. Gromov, "Asymptotic invariants of infinite groups," 1993; A. Dranishnikov, "Asymptotic dimension," arXiv:math/0703766; J. Fraser, Assouad dimension definition; M. Miller, J. Širáň, "Moore graphs and beyond: a survey of the degree/diameter problem" (2005).
