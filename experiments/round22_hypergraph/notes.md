# Round-22 common-source recovery hypergraph collapse

## Model

Let $H=(V,E)$ be a finite hypergraph with nonempty edges and nonnegative rational vertex weights
$w$. The common source has $X_t=\{0,1\}^t$ (so $2^t$ input states). Each vertex $v$ sends a message
which is a partition of $X_t$ into $q_v\ge1$ classes; the message cost is $\log_2 q_v$ (or
$\lceil\log_2 q_v\rceil$). For every hyperedge $e\in E$, the tuple of messages at all vertices in
$e$ must jointly recover the **complete** input $X_t$, i.e. the joint transcript map on $e$ is
injective. Define the fractional hypergraph cover LP
\[
\tau_f^w(H)=\min\Big\{\sum_v w_v x_v: x_v\ge0,\ \sum_{v\in e}x_v\ge1\ \forall e\in E\Big\}.
\]

## Collapse theorem

For every finite hypergraph with nonempty edges and every nonnegative rational weight vector,
\[
\lim_{t\to\infty}\frac{C_t^w(H)}{t}
=\lim_{t\to\infty}\frac{C_t^{w,\mathrm{ceil}}(H)}{t}
=\tau_f^w(H).
\]
Indeed the same formula holds for the entire positive rate region: every rational vector
$y\in\mathbb{Q}_{\ge0}^V$ satisfying $\sum_{v\in e}y_v\ge1$ for all $e$ is asymptotically
realizable with normalized weighted cost approaching its local value.

### Lower bound (all finite $t$)

For every edge $e$, injectivity of the joint transcript into $\prod_{v\in e}[q_v]$ implies
\[
\prod_{v\in e}q_v\ge |X_t|=2^t
\quad\Longrightarrow\quad
\sum_{v\in e}\log_2 q_v\ge t
\quad\text{and}\quad
\sum_{v\in e}\lceil\log_2 q_v\rceil\ge t.
\]
Thus $c_v=\log_2 q_v$ (or $\lceil\log_2q_v\rceil$) is a feasible vector for the LP scaled by $t$,
and both weighted costs are at least $t\tau_f^w(H)$. This argument is valid for arbitrary
(nonlinear, deterministic) partitions.

### Upper bound: fractional cover + MDS code

Choose a rational optimal extreme point $x$ of the LP (rational coefficients imply a rational
finite optimum; our exact vertex enumeration also certifies small cases). Write $x_v=a_v/D$ with
integers $a_v,D\ge1$. Since every edge sum is at least $1$, $\sum_v a_v\ge D$. Choose a scale
$k\ge1$ and put
\[
R=kD,\qquad r_v=ka_v,\qquad M=\sum_v r_v,\qquad
s=\max(1,\lceil\log_2 M\rceil),\qquad q=2^s,\qquad t_0=Rs.
\]
Because $M\le q$ there exist $M$ distinct elements $\alpha_1,\dots,\alpha_M\in\mathbb{F}_q$.
Use the Vandermonde MDS generator with rows $(1,\alpha_i,\dots,\alpha_i^{R-1})$ and distribute
$r_v$ coordinates of the resulting codeword to vertex $v$. Every edge has at least
$\sum_{v\in e}r_v\ge R$ coordinates, and any $R$ coordinates of an MDS codeword recover the
$R$ symbols of the input in $\mathbb{F}_q$ (equivalently $t_0=Rs$ bits). Vertex $v$ sends
$r_v$ symbols ($s r_v$ bits), so its alphabet has $q_v=2^{sr_v}$ classes and its weighted cost is
$w_v s r_v$. Hence
\[
\sum_v w_v s r_v=sR\sum_v w_v x_v=t_0\tau_f^w(H).
\]
This is linear over $\mathbb{F}_2$ after expanding extension-field symbols to $s$ bits. It uses
the standard extended/Vandermonde MDS property (equivalently a Reed–Solomon evaluation code;
for a general use of $M\le q$ finite evaluation points no infinity point is needed). The same
construction works for any rational feasible $y$ by taking shares proportional to $y$.

### All $t$ and periodicity/rounding

- At $t_0=Rs$ equality holds exactly. Concatenating independent blocks gives exact equality at
  every multiple of $t_0$.
- For an arbitrary $t=at_0+b$ with $0\le b<t_0$, concatenate $a$ blocks and let every vertex
  additionally send all $b$ leftover bits (cost $Wb$ per block of $t$ bits). Therefore
  \[
  t\tau_f^w(H)\le C_t^w(H)\le at_0\tau_f^w(H)+Wb,
  \]
  so dividing by $t$ and sending $t\to\infty$ yields convergence from both sides. The overhead
  is $O(t_0)$, not an equality claim for nonmultiples of $t_0$.
- Finite-blocklength rounding is explicit: denominator $D$, scale $k$, total share count
  $M=k\sum a_v$, extension degree $s=\lceil\log_2 M\rceil$, field size $q=2^s\ge M$, block
  length $t_0=Rs$. For $M=1$ we use the harmless choice $s=1,q=2$.

## Exact checks

- Exact rational LP vertex enumeration on five hypergraphs: triangle-pair ($\tau=3/2$),
  path $P_3$ ($\tau=1$), complete 3-uniform $K_4^{(3)}$ ($\tau=4/3$ — a genuine denominator-3
  example), weighted triangle ($\tau=5/2$), single 3-hyperedge ($\tau=1$).
- Exact Vandermonde/MDS constructions for all five with scales $k=1,2$: all $R$-row subsets
  checked full rank over $\mathbb{F}_{2^s}$ ($s\le5$), totals $M\le q$, edge share sums
  $\ge R$, exact weighted cost $=t_0\tau$, and F2-linearity of scalar multiplication checked.
- Exact exhaustive partition search on $X_t$ for $t=1$ (2 states) and $t=2$ (4 states):
  triangle-pair has exact ceiling costs 2 bits at $t=1$ (lower $1.5$) and 3 bits at $t=2$
  (equality $t\tau=3$); path $P_3$ attains $t\tau$ at $t=1,2$. This records finite-blocklength
  rounding where it differs from the LP lower bound.
- Exact block/remainder upper-bound arithmetic for the triangle MDS block $t_0=4$ at
  $t=4,5,8,9,40,43$, verifying lower $\le$ upper for all tested lengths.
- Fixed bounded alphabets: if $q_v\le B$ for all $v$ independent of $t$, an edge of size
  $|e|$ has at most $B^{|e|}$ transcripts, strictly less than $2^t$ once $t>|e|\log_2B$;
  recovery is impossible. Growing/unbounded message alphabets are essential.
- Linear versus nonlinear: the lower bound covers all deterministic nonlinear partitions, while
  the MDS construction is linear over $\mathbb{F}_2$ (after field expansion), so nonlinearity
  cannot beat the asymptotic LP and linear codes already attain it.

## Coding-theory relationships and scope

The construction is an MDS erasure-code argument: a hyperedge is a set of coordinates whose total
number must reach the code dimension $R$; all MDS codes (Reed–Solomon/Vandermonde here, and more
generally any linear/nonlinear MDS family with length $M\le$ alphabet bound) play the same role.
It is the finite common-source full-recovery analogue of distributed-storage MDS codes (any $R$
of $M$ shares recover the file) and of combination-network/source-recovery accounting where each
hyperedge corresponds to a receiver with access to a subset of shares. Multilevel diversity coding
adds receiver/decoding classes and is not fully modeled here; fixed-alphabet, exact nonmultiple
finite-blocklength optima, non-MDS/non-linear code restrictions, and general multilevel/democratic
constraints remain outside the proved theorem.

No priority, completed-theory, quantum, relativity, biological or agency claim is made. The
independent audit lane reimplements the LP, MDS rank/accounting and finite exact partition checks.
