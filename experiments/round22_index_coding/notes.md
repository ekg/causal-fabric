# Round-22 persistent incompatibility: finite operational instances, C_infinity, and C5

## Operational instance and C_infinity

A finite operational instance $I$ consists of:
- a base input set $X_0$ and t-fold input $X_t=(X_0)^t$;
- a broadcast map $B_t:X_t\to\mathcal{Y}_t$ (arbitrary deterministic function, nonlinear allowed);
- for every receiver $i$ a side-information map $S_i$ and demand map $D_i$.

Feasibility means that for every $i$ and all $x,x'\in X_t$,
\[
B_t(x)=B_t(x')\ \text{and}\ S_i(x)=S_i(x')
\quad\Longrightarrow\quad D_i(x)=D_i(x').
\]
Define the operational t-block cost and asymptotic cost
\[
C_t(I)=\inf_{B_t\text{ feasible}}\log_2|\operatorname{im}B_t|,
\qquad
C_\infty(I)=\lim_{t\to\infty}\frac{C_t(I)}{t}
\]
when the limit exists. (If a cost ceiling is used, it is $\min r\in\mathbb Z:|\operatorname{im}B_t|\le2^r$; in this lane binary broadcast alphabets are powers of two.)

For compositional instances such as the repetition family below, concatenating independent blocks by taking the product of message alphabets and operating decoders blockwise gives
\[
C_{t+s}(I)\le C_t(I)+C_s(I).
\]
By Fekete's lemma for subadditive sequences, $\lim_{t\to\infty}C_t(I)/t$ exists and equals $\inf_t C_t(I)/t$ (with the explicit lower/upper bounds below pinning its value when tight). This is the justification for $C_\infty$; no limit is inferred from small-block failures alone.

## C5 instance and exact calibration

Let $X_0=\{0,1\}^5$; receiver $i\in\mathbb Z/5\mathbb Z$ wants $x_i$ and knows the two neighboring bits $x_{i-1},x_{i+1}$. The t-fold input is $t$ independent copies.

### MAIS/cardinality local relaxation = 2

The symmetric side-information graph is $C_5$. Because every edge is bidirectional, an induced subgraph is acyclic iff it is independent; the maximum acyclic induced subgraph has size $\alpha(C_5)=2$ (five maximum sets $\{i,i+2\}$). Fixing messages outside an independent set $S$, all $2^{|S|}$ assignments on $S$ must yield distinct broadcasts (some receiver in $S$ differs), so $|\mathcal{Y}_t|\ge2^2$ per copy and
\[
C_t(C_5)\ge 2t \quad\text{for all }t\ge1.
\]
This is the named failed local relaxation: it gives rate $2$ bits/copy, strictly below $5/2$.

### Shannon entropy lower bound = 5/2 for every t

Let $X_i$ be the uniformly random t-bit message of receiver i, mutually independent, and let $Y=B_t(X)$ be the broadcast transcript. Put $h(S)=H(\{X_i:i\in S\}\cup\{Y\text{ if }Y\in S\})$, with variables $X_0,\dots,X_4,Y$. Normalize for arbitrary t:
\[
H(X_i)=t,\quad H(X_S)=|S|t,\quad H(Y,X_{\rm all})=H(X_{\rm all})=5t,
\]
and decoding gives the five equalities
\[
H(Y,X_{i-1},X_{i+1})=H(Y,X_{i-1},X_i,X_{i+1})\qquad(i\in\mathbb Z/5).
\]
The standard Shannon inequalities (monotonicity and submodularity $h(A)+h(B)\ge h(A\cap B)+h(A\cup B)$) include these seven inequalities (masks: $X$ bits $0..4$, $Y$ bit 5):
\[
\begin{array}{ll}
I_1: h(9)+h(32)-h(0)-h(41)\ge0,&
I_2: h(18)+h(32)-h(0)-h(50)\ge0,\\
I_3: h(21)+h(49)-h(17)-h(53)\ge0,&
I_4: h(39)+h(61)-h(37)-h(63)\ge0,\\
I_5: h(46)+h(59)-h(42)-h(63)\ge0,&
I_6: h(51)+h(57)-h(49)-h(59)\ge0,\\
I_7: h(53)+h(60)-h(52)-h(61)\ge0.&
\end{array}
\]
where masks are subsets of $\{X_0,\ldots,X_4,Y\}$ (e.g. $h(9)=H(X_0,X_3)=2t$, $h(18)=H(X_1,X_4)=2t$, $h(17)=2t$, $h(21)=3t$, $h(63)=5t$). The five decoding equalities are
\[
E_0: h(50)=h(51),\ E_1: h(37)=h(39),\ E_2: h(42)=h(46),\
E_3: h(52)=h(60),\ E_4: h(41)=h(57).
\]
An exact symbolic combination (verified in `core.py` with `Fraction` coefficients) gives
\[
\sum_{j=1}^7 I_j+\sum_{i=0}^4 E_i
=2h(32)+5t-2h(63)=2H(Y)-5t\ge0.
\]
Thus $H(Y)\ge 5t/2$ for every deterministic code and every $t$. Since $H(Y)\le\log_2|\mathcal{Y}_t|$, we have
\[
\frac{C_t(C_5)}{t}\ge \frac52\quad\text{for all }t\ge1.
\]
This proof uses only Shannon inequalities and applies to nonlinear codes; no non-Shannon inequality is needed for C5.

### Matching codes and exact finite blocks

- **t=1 scalar binary:** send $y_0=x_0\oplus x_1,\ y_1=x_2\oplus x_3,\ y_2=x_4$. All five receivers decode using the known neighbor pair; broadcast has 8 classes (3 bits). Shannon lower $2.5$ plus integer binary bits implies scalar binary cost is exactly 3 bits.
- **t=2 vector linear:** let $W_i\subset\mathbb F_2^5$ be 2-dimensional subspaces with bases
  \[
  \begin{array}{c|cc}
  i & A_i^{(0)} & A_i^{(1)}\\\hline
  0&00001&01000\\
  1&00100&01000\\
  2&01100&10010\\
  3&01010&10100\\
  4&00001&01010
  \end{array}
  \]
  and broadcast $y=\sum_{i=0}^4 (x_{i,0}A_i^{(0)}+x_{i,1}A_i^{(1)})\in\mathbb F_2^5$ (5 bits for 2 copies, rate $5/2$). Explicit linear decoder masks are checked for all 1024 inputs; broadcast rank is 5 and all 32 broadcast values occur with fiber size 32. Combined with $H(Y)\ge5$ bits, $C_2=5$ bits exactly.
- **all t / C_infinity:** concatenate $\lfloor t/2\rfloor$ blocks of the t=2 code and, if $t$ is odd, one scalar block. Then $C_t\le 5\lfloor t/2\rfloor+3(t\bmod2)=\frac52t+\frac12(t\bmod2)$, while $C_t\ge\frac52t$; hence
  \[
  \lim_{t\to\infty}\frac{C_t(C_5)}{t}=\frac52,\qquad C_\infty(C_5)=\frac52.
  \]

### Persistent-gap family and failed relaxation identification

For the t-fold repetition family $C_5^{(t)}$ ($t\ge1$), the independently justified MAIS/cardinality relaxation is $2t$ bits while the Shannon/operational lower bound is $5t/2$ bits: a strict gap $t/2>0$ for every $t\ge1$, persisting under arbitrary deterministic joint encoding. At even $t$ the vector code attains $C_t=5t/2$; $C_\infty=5/2$. Thus the **MAIS/cardinality relaxation fails**; the **Shannon entropy relaxation is tight** on C5. Scalar binary one-shot rate 3 is also not asymptotically optimal; batching to t=2 removes the scalar obstruction while preserving the 5/2 gap over MAIS. Whether a larger family separates a stronger non-Shannon relaxation remains an explicit campaign target and is not claimed here.

## Scope

This lane proves exact lower/upper bounds for C5, constructs explicit nonlinear-definition-compatible partition/decoder codes, and gives the exact $C_\infty$ justification via subadditivity. It does not claim a general classification of persistent gaps, a non-Shannon separation, priority, or any general network/quantum/physics statement. Independent audit lane reimplements scalar/vector checks, MAIS, block bounds and the entropy combination.
