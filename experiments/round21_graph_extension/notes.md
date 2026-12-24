# Round-21 lane `round21_graph_extension` — model and graph extensions

Owner `round21-graph-extension`; baseline `d5e9a35`; self-contained exact
int/Fraction and symbolic `log_2(p)`-coefficient arithmetic; no floats/RNG/
clock/third-party/sibling imports.

## 1. Prime-power `b^2` joint-encoding extension

For a base state space of size `b^2` with `b=p` a prime power, `t` copies have
`b^{2t}=p^{2t}` states, identified with `GF(q)^2` for `q=p^t`.  The `q+1`
linear-function directions `x+c y` (`c in GF(q)`) and `y` give `q+1` pairwise
orthogonal `q`-class partitions of `GF(q)^2`.  Repeating the Round-21
joint-encoding proof with `log_2 q = t log_2 p` gives, for constants allowed and
any nonnegative vertex weights `w`:

```
C_t^{p,w}(H) = C_t^{p,w,ceil?}(attained) = 2t log_2(p) * tau_f^w(H)
```

for every `t` such that `p^t+1 >= chi(H_{1/2})` for an optimal half-integral
fractional vertex cover.  For `p=2` this is exactly the four-state
`C_t=2t tau_f` theorem.  `GF(2^t)` and `GF(3^t)` (`t<=2`) fields and all
direction partitions are verified exactly; `K_m` (`m<=p^t+1`) constructions
are checked for `p=3`, `t=1,2`.  For a non-prime-power `b` (for example
`b=6`), existence of the needed complete family of orthogonal partitions is a
classical open/obstructed design question and is **not** claimed.

## 2. Bipartite all-`t` exactness (no threshold)

If `H` is bipartite, the vertex-cover LP is integral (`tau_f(H)=tau(H)`), so an
optimal half-integral cover has only `0` and `1` values.  The construction uses
only constants (`q=1`) and discrete partitions (`q=4^t`) and already attains
the lower bound `2t tau(H)` for every `t>=1`, with no need for projective
directions.  All 26 bipartite graphs in the 52-graph `n<=5` atlas are
independently checked at `t=1,2,3` with actual partitions.

## 3. Ceiling rounding scope

For four-state `p=2`, `q=2^t` is a power of two, so `log_2 q=t` and the log
and ceiling constructions coincide exactly.  For `p=3`, `q=3^t` is not a
power of two, so `ceil(log_2 q)> t log_2 3`; for example `K4` at `t=1` has
per-vertex ceiling `ceil(log_2 3)=2`, total ceiling `8` bits, whereas the real
log cost is `4 log_2 3 < 8`.  Thus the exact log formula does not imply an
exact ceiling formula for non-power-of-two base sizes; only the ceiling lower
bound and rounding scope are recorded.

## 4. Scope boundaries preserved

- **High girth:** Round-20 `R20GRAPH-12` remains conditional on the verified
  LPS/Hoffman/Friedman/Erdos source ledger (scanned/metadata caveats retained).
  The joint `t`-copy theorem is a global growing-alphabet result and is not
  used to claim an unconditional high-girth/batching separation.
- **CSP/coloring:** One-shot uniform binary cap remains equivalent to
  3-colorability (Round 20).  For `t`-copy uniform `q=p^t` partitions,
  feasibility is homomorphism to the orthogonality graph `G_q`; the `q+1`
  projective directions give a `K_{q+1}` clique so `(q+1)`-colorability is
  sufficient, while exactness of `chi(G_q)=q+1` for `q>=4` (and non-prime-power
  `q`) remains open.  One-shot feasibility remains NP-hard via 3-coloring,
  while regularized cost is LP-tight by the joint-encoding theorem; no general
  growing-template CSP/hierarchy claim is made.
- **Weighted graph scope:** joint weighted log/ceiling equality is proved in
  `round21_joint_encoding`; the distinct Round-20 one-shot weighted graph
  minimization question remains open and is not conflated with joint
  encoding.

## 5. Open list

Exact non-power-of-two ceiling formula; `chi(G_q)` for `q>=4`/non-prime-power
`q`; unconditional high-girth/batching separation; general weighted one-shot
graph minimization; general growing-template CSP/hierarchy complexity.
