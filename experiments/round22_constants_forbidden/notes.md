# Round-22 constants-forbidden joint encoding

## Setup

Let $H=(V,E)$ be a finite simple graph, $w_v\in\mathbb{Q}_{\ge0}$, and let the common t-copy input be
$X_t=\mathbb{F}_2^{2t}\cong\mathbb{F}_{2^t}^2$ with $N_t=4^t$ states. A vertex sends a partition of
$X_t$ into $q_v$ nonempty classes. In the **constants-forbidden** model every message is nonconstant,
so $q_v\ge2$. On every edge $uv\in E$, the meet of the two partitions must be discrete (each pair of
classes intersects in at most one state); equivalently for linear constructions the two kernels intersect
only in $0$, and for arbitrary partitions every pair of states is separated by at least one endpoint.

Define
\[
W=\sum_v w_v,\qquad
\tau_f^w(H)=\min\Big\{\sum_v w_v x_v: x_v\ge0,\; x_u+x_v\ge1\ \forall uv\in E\Big\}
\]
and the two costs
\[
C_{t,+}^w(H)=\inf\sum_v w_v\log_2 q_v,\qquad
C_{t,+}^{w,\mathrm{ceil}}(H)=\inf\sum_v w_v\lceil\log_2 q_v\rceil.
\]

## Theorem (thresholded weighted constants-forbidden law)

For every finite simple graph $H$, nonnegative rational weights $w$, and every half-integral optimal
fractional vertex cover $x\in\{0,\tfrac12,1\}^V$, let
\[
V_0=\{v:x_v=0\},\quad V_{1/2}=\{v:x_v=\tfrac12\},\quad V_1=\{v:x_v=1\}.
\]
Put $\chi=\chi(H[V_{1/2}])$ (with $\chi=0$ if $V_{1/2}$ is empty), and define
\[
T_{\mathrm{dir}}=\min\{t\ge1:2^t+1\ge\chi\},\qquad
T_{\mathrm{aff}}=
\begin{cases}
1,&V_1=\varnothing,\\
\min\{t\ge1:2^{2t-1}-|V_{1/2}|2^{t-1}\ge |V_1|\},&V_1\ne\varnothing,
\end{cases}
\]
\[
T(x)=\max(1,T_{\mathrm{dir}},T_{\mathrm{aff}}).
\]
Then for every integer $t\ge T(x)$,
\[
C_{t,+}^w(H)=C_{t,+}^{w,\mathrm{ceil}}(H)=W+(2t-2)\tau_f^w(H).
\]
Moreover every finite graph with $n\ge1$ vertices satisfies the uniform sufficient threshold
\[
t\ge \lceil\log_2(n+2)\rceil.
\]

### Proof

**Lower bound.** Since every message is nonconstant, $q_v\ge2$ and $c_v=\log_2 q_v\ge1$. The
discrete-meet edge condition implies $q_uq_v\ge4^t$, hence $c_u+c_v\ge2t$. For $t\ge2$ set
$x_v=(c_v-1)/(2t-2)\ge0$. For every edge,
\[
x_u+x_v=\frac{c_u+c_v-2}{2t-2}\ge\frac{2t-2}{2t-2}=1,
\]
so $x$ is a fractional vertex cover and
\[
\sum_v w_v c_v=\sum_v w_v\bigl(1+(2t-2)x_v\bigr)\ge W+(2t-2)\tau_f^w(H).
\]
The same argument with $c_v=\lceil\log_2 q_v\rceil$ works, since $c_v\ge1$ and
$c_u+c_v\ge\lceil\log_2 q_u+\log_2 q_v\rceil\ge2t$ (or simply
$\lceil\log q_u\rceil+\lceil\log q_v\rceil\ge\log q_u+\log q_v\ge2t$). At $t=1$ the lower
bound from $c_v\ge1$ is only $W$, which is sharp exactly when $H$ is 3-colourable (all messages
can use the three balanced binary matchings of four states).

**Upper construction.** Fix an optimal half-integral cover $x$. Use the fixed F2-linear functional
$\ell(x,y)=x_0$ on $\mathbb{F}_{2^t}^2$.
- For $v\in V_0$, send $\ell$: $q_v=2$, cost $1$, kernel a hyperplane.
- For $v\in V_{1/2}$, choose one of the $2^t+1$ projective directions of $\mathbb{F}_{2^t}^2$;
  send a nonzero $\mathbb{F}_{2^t}$-linear functional $L_c(x,y)=x+cy$ (or $L_\infty=y$), with
  $q_v=2^t$, cost $t$, kernel a one-dimensional $\mathbb{F}_{2^t}$-subspace. Choose directions by a
  proper colouring of $H[V_{1/2}]$, possible since $\chi\le2^t+1$.
- For $v\in V_1$, choose a distinct binary vector $z_v$ in the affine hyperplane
  $\{z:\ell(z)=1\}$ avoiding every kernel used by a half-vertex adjacent to $v$; in fact avoiding
  the union over all half-vertices costs nothing asymptotically and gives the stated threshold.
  The intersection of a $t$-dimensional F2-subspace (a half kernel) with $\{\ell=1\}$ has at most
  $2^{t-1}$ vectors, so the number of available vectors is at least
  $2^{2t-1}-|V_{1/2}|2^{t-1}\ge|V_1|$. Send a rank-$(2t-1)$ linear map with kernel
  $\operatorname{span}(z_v)$; equivalently the coset partition of the $2$-element line, giving
  $q_v=2^{2t-1}$, cost $2t-1$.

All edge types have trivial kernel intersection: $V_0$--$V_0$ and $V_0$--$V_{1/2}$ are nonedges by
the cover constraints; $V_{1/2}$--$V_{1/2}$ directions are distinct; $V_1$--$V_1$ generators are
distinct and over $\mathbb{F}_2$ distinct nonzero vectors have distinct lines; $V_0$--$V_1$ and
$V_{1/2}$--$V_1$ hold because $\ell(z_v)=1$ and $z_v$ avoids the half kernel. Thus every edge
meet is discrete. The weighted cost is
\[
\sum_{v\in V_0}w_v\cdot1+\sum_{v\in V_{1/2}}w_v\cdot t+\sum_{v\in V_1}w_v\cdot(2t-1)
= W+(2t-2)\Big(\sum_{v\in V_{1/2}}\tfrac{w_v}{2}+\sum_{v\in V_1}w_v\Big)
=W+(2t-2)\tau_f^w(H).
\]
Every class count is a power of two, so ceiling and logarithm costs coincide and attain the lower
bound. The uniform threshold follows since $n\ge\chi$ and if $2^t\ge n+2$ then
$2^{t-1}(2^t-|V_{1/2}|)\ge2^t\ge n\ge|V_1|$.

## Exact, finite, and negative results

- **Atlas:** all 52 unlabelled graphs on $n\le5$ (counts 1,2,4,11,34) are constructed on actual
  $4^t$ states at an optimal cover's required threshold and one step above; all edge meets and exact
  weighted log/ceiling costs pass. Weighted checks cover all 218 integer-weight cases on $n\le4$
  with weights in $\{1,2\}$, plus two rational/zero-weight examples.
- **t=1 base:** exhaustive enumeration over all 15 partitions of four states on all 18 unlabelled
  graphs $n\le4$ (both constants-forbidden and constants-allowed, 36 rows) finds the only
  constants-forbidden positive gap on $n\le4$ at $K_4$: product $32$ ($5$ bits) versus the lower
  bound $W=4$ bits. At $t=1$, equality $C_{1,+}=W$ holds exactly for 3-colourable graphs.
- **Stars:** for $K_{1,k}$, $C_{t,+}=2t+k-1=W+(2t-2)\tau_f$ for all $t\ge1,k\ge1$; the lower
  bound is $\prod q_v\ge4^t\cdot2^{k-1}$ (some leaf has $q\ge m\ge2$ and the center needs
  $q_c\ge4^t/m$), and the center/leaf linear construction attains it.
- **Constants allowed vs forbidden:** replacing every constant partition in a constants-allowed
  realization by any binary partition preserves discrete meets (neighbors of a constant are
  necessarily discrete, and constant vertices form an independent set), adding at most $W$ to the
  cost. Hence $0\le C_{t,+}^w-C_t^w\le W$; once the thresholded laws for both models hold, the
  difference is exactly $W-2\tau_f^w\in[0,W]$.
- **Prime-power alphabets (naive extension refuted):** for odd prime $p$ and input size
  $N=p^{2t}$ (odd), the star $K_{1,2}$ has constants-forbidden integer-class product at least
  $2(N+1)$, while the unqualified same-formula prediction is $2N$. Already at $p=3,t=1$, the exact
  minimum is $20$ versus predicted $18$ (gap $\log_2(10/9)>0$). The rounded construction with center
  $q_c=(N+1)/2$ and leaves $q=2$ meets discrete and attains $2(N+1)$; the ratio gap is $O(1/p^{2t})$,
  so its normalized gap vanishes in the limit. General prime-power exact finite-blocklength formulas
  and ceiling-rounding laws remain open.
- **Upper/lower bit capacities:** if each vertex has a bit cap $\beta_v$ ($q_v\le2^{\beta_v}$), feasibility
  requires $\beta_v\ge1$ and $\beta_u+\beta_v\ge2t$ on every edge. The capped lower-bound LP adds
  $c_v\le\beta_v$ to the constraints $c_v\ge1$, $c_u+c_v\ge2t$; concrete K2/K3 certificates verify
  exact feasibility at caps $(1,1)$ for $t=1$, $(1,3)$ for $t=2$ (profile $q=(2,8)$, product 16),
  infeasibility of $(1,2)$ for $t=2$ (max product 8<16), and equality at $(2,2,2)$ for K3 at $t=2$.
  General capped non-threshold optimization remains open.
- **Uniform mandatory dimensions on cliques:** for $K_m$ with uniform $r_v=r\le t$, the LP
  $c_v\ge r$, $c_u+c_v\ge2t$ has unique optimum $c_v=t$ and value $mt$ (summing all pair inequalities).
  The all-half projective construction attains $mt$ bits with $q_v=2^t$ iff $m\le2^t+1$; equality would
  force every pair inequality tight and hence all $q_v=2^t$. Thus $m>2^t+1$ is a threshold obstruction
  for this LP equality (exact $t=1$ obstruction on K4; general non-projective equality beyond $2^t+1$
  remains open). The separate K4 calibration with arbitrary per-vertex mandatory dimensions is detailed next.
- **Mandatory dimensions and general LP:** for the LP $\min\sum_v w_vc_v$ subject to
  $c_v\ge r_v$ and $c_u+c_v\ge2t$, the K4 example with $r_v=1$ calibrates the realization question:
  at $t=1$ the LP optimum is $4$ bits but no four pairwise-compatible binary partitions of four states
  exist (only three projective lines in $\mathbb{F}_2^2$; exact optimum is $5$ bits); at $t=2$ the
  LP optimum $8$ bits is attained by four $\mathbb{F}_4$-projective directions. General eventual
  realizability and capacities remain open.
- **Below-threshold and non-clique general behavior:** only the $t=1$ exhaustive atlas, stars, and
  the explicit construction thresholds are proved here; exact below-threshold costs for general
  graphs and non-prime-power ceiling formulas remain open.

## Scope and audit

All evidence modules use exact integers/Fractions only. Finite atlas checks are bounded certificates
and do not substitute for the analytic all-finite-graph proof. No quantum, relativity, biological,
agency, completed-theory, or priority claim is made. Independent audit lane
`round22_constants_forbidden_audit` re-derives the lower bound, thresholds, exact base and prime-power
counterexample with its own implementation.
