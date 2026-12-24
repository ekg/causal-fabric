# Round-22 campaigns: multiple sources, index coding, entropy/matroid obstructions

All arithmetic is exact (`int`/`Fraction`); no floats/RNG/clock/third-party/sibling imports.

## 1. Independent sources and observation topology: distributed XOR

**Model.** Let $X,Y$ be independent t-bit sources. In the **common-source** model both encoders
observe $(X,Y)$ and their joint transcript must determine $Z=X\oplus Y$. In the **distributed**
model vertex 0 observes only $X$, vertex 1 observes only $Y$, and the joint transcript must again
determine $Z$.

- Common-source: $|\operatorname{im}M_0\times\operatorname{im}M_1|\ge|\{X\oplus Y\}|=2^t$,
  hence total cost $\ge t$ bits; send $X\oplus Y$ on one vertex attains $t$.
- Distributed: each local encoder must be injective. If $f(x)=f(x')$ for $x\ne x'$, fix any $y$;
  the joint transcript is unchanged while $X\oplus Y$ differs. Therefore $|{\rm im}f|,|{\rm im}g|
  \ge2^t$ and total cost $\ge2t$; sending raw $X$ and $Y$ attains $2t$.

Exact exhaustive partition enumeration on 2-state and 4-state local alphabets gives distributed
minimum products $4$ and $16$ (bits $2$ and $4$), common-source $2$ and $4$ (bits $1$ and $2$), and
gap $t$ bits for $t=1,2$; the injectivity proof gives the strict gap $t$ for every $t\ge1$ (1
bit per copy, non-vanishing after normalization). This is a source/topology distinction: the same
recovery function and message-edge hypergraph has different cost depending on whether encoders
have joint or separate observation of independent sources. The common-source fractional-cover LP
bound fails exactly because local observation forbids arbitrary joint encoding.

## 2. Side-information topology: undirected vs directed triangle index coding

- **Undirected triangle $K_3$:** receiver $i$ knows the other two messages. Broadcast
  $Y=X_0\oplus X_1\oplus X_2$ (one bit per copy; t-bit XOR for t copies). Each receiver subtracts
  its two known messages. Lower: fix the other two t-bit messages; all $2^t$ values of $X_i$ must
  yield distinct broadcasts, so $q\ge2^t$ and cost $\ge t$. One-shot has 2 classes (1 bit); exact
  $C_t=t$, $C_\infty=1$.
- **Directed 3-cycle:** receiver 0 knows $X_1$, receiver 1 knows $X_2$, receiver 2 knows $X_0$.
  Broadcast $y_0=X_0\oplus X_1,\ y_1=X_1\oplus X_2$ (2 bits/copy, $q=4$ one-shot; all 8 inputs
  verified). Decoding: $X_0=y_0\oplus X_1$; $X_1=y_1\oplus X_2$; $X_2=y_1\oplus(y_0\oplus X_0)$.
  Exact lower: in entropy notation, decoding gives $h(Y,X_1)=h(Y,X_0,X_1)$ and
  $h(Y,X_2)=h(Y,X_1,X_2)$; submodularity on $\{Y,X_0,X_1\}$ and $\{Y,X_1,X_2\}$ gives
  $h(Y,X_2)\ge H(X_0,X_1,X_2)=3t$, hence $H(Y)\ge h(Y,X_2)-H(X_2)\ge2t$. Thus $C_t=2t$ and
  $C_\infty=2$; the exact symbolic combination is checked in `core.py`. The side-information
  direction changes the asymptotic rate from 1 to 2 despite the same three vertices and demands.

## 3. Non-Shannon entropy cone witness (Zhang–Yeung inequality)

The Zhang–Yeung inequality for four variables (classical non-Shannon entropy inequality; see
`round22_sources`) is
\[
I(A;B)+I(A;CD)+3I(C;D\mid A)+I(C;D\mid B)-2I(C;D)\ge0.
\]
Consider the 4-variable set function
\[
h(\{i\})=2,\quad h(\{0,1\})=4,\quad h(\{0,2\})=h(\{0,3\})=h(\{1,2\})=h(\{1,3\})=h(\{2,3\})=3,
\]
and $h(S)=4$ for every $|S|\ge3$ (with $h(\varnothing)=0$). Exact checks over all $2^4$ subsets
verify normalization, monotonicity and every submodularity inequality, so $h$ is a Shannon
polymatroid. Its mutual informations are
\[
I(A;B)=0,\quad I(A;CD)=1,\quad I(C;D|A)=0,\quad I(C;D|B)=0,\quad I(C;D)=1,
\]
so the ZY expression equals $0+1+0+0-2=-1<0$. Because every entropic vector satisfies ZY, this
polymatroid is not entropic; it certifies that the Shannon cone is strictly larger than the
entropic cone and that Shannon inequalities alone are not a complete entropy-cone characterization.

## 4. Matroid representability obstruction (Vámos matroid / Ingleton inequality)

On ground set $E=\{0,\dots,7\}$ partition into four pairs $A=\{0,1\},B=\{2,3\},C=\{4,5\},
D=\{6,7\}$, define rank $r(S)=|S|$ for $|S|\le3$, rank $3$ for the five 4-sets
$A\cup B,A\cup C,A\cup D,B\cup C,B\cup D$ (the nonbases), and rank $4$ otherwise (including
$C\cup D$). Exact enumeration of all 256 subsets verifies matroid normalization, monotonicity,
rank bounds and all submodularity inequalities. Ingleton's inequality for four subsets is
\[
r(X_1\cup X_2)+r(X_1\cup X_3)+r(X_1\cup X_4)+r(X_2\cup X_3)+r(X_2\cup X_4)
\ge r(X_1)+r(X_2)+r(X_3\cup X_4)+r(X_1\cup X_2\cup X_3)+r(X_1\cup X_2\cup X_4).
\]
For $(X_1,X_2,X_3,X_4)=(A,B,C,D)$, the left side is $5\cdot3=15$ and the right side is
$2+2+4+4+4=16$: defect $-1$. Linearly representable matroids over any field satisfy Ingleton, so
the Vámos matroid is not representable over any field. This is an exact representability/linear
obstruction, distinct from the Shannon-vs-entropic separation above (Ingleton is necessary for
representable matroids, not a general entropy inequality).

## 5. Structural scope (minimal ingredients; no universal classification claimed)

Proved collapse regimes: finite common-source full-recovery hypergraphs collapse to
$t\tau_f$ (R22HG); pairwise graph joint encoding with constants allowed collapses to
$2t\tau_f$ beyond threshold (R21JE/R22CF); undirected triangle and directed 3-cycle rates are
exact constants (1 and 2) matching their simple cut/MAIS bounds.

Proved persistent-separation regimes: distributed XOR local observation gap $t$ for all $t$;
$C_5$ index-coding gap $t/2$ (Shannon $5t/2$ vs MAIS $2t$); constants-forbidden stars have an
additive finite-t gap $W-2\tau$ that vanishes after normalized batching.

Obstruction certificates: non-Shannon ZY polymatroid (Shannon cone strictly wider than entropic
cone), Vámos/Ingleton (linear representability obstruction). A general necessary-and-sufficient
classification of collapse versus persistent incompatibility, copy-lemma/DFZ-strength gaps,
nonlinear/linear network coding separations, and decidability/undecidability boundaries remain
explicit open/undecidability frontiers; no priority or completed-classification claim is made.

Primary-source records, URLs/versions/quotes/hashes and caveats are in the dedicated
`round22_sources` lane; independent recomputation of the exact witnesses is in
`round22_campaigns_audit`.
