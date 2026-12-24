# Round-22 physical locality, spacetime/layout and distributed execution

All computations are exact int/Fraction; costs are reported as separate vectors with declared
conventions (no conflation of information, communication, bit-distance, volume, depth).

## 1. Conflicting layouts and independent-copy rearrangement

On four sites, task graph $G_1$ is path $0-1-2-3$ and $G_2$ is path $0-2-1-3$. For a linear layout
$\pi$ define $L(\pi,G)=\sum_{uv\in E(G)}|\pi(u)-\pi(v)|$. Exhausting all 24 permutations:
- minimum layout cost of each graph is 3 (optimal layouts $0,1,2,3$ / reverse for $G_1$, and
  $0,2,1,3$ / reverse for $G_2$ — disjoint optimal layout sets);
- the minimum combined cost of one shared layout is 8, whereas separate layouts sum to 6; the
  conflict gap is 2.
Thus one shared physical ordering cannot realize both task optimalities. If $t$ independent
copies may each be rearranged separately, total cost $t(3+3)=6t$ is attainable and the conflict is
**resolved by independent-copy rearrangement**. If all copies must share one physical ordering,
the per-copy gap $\ge2$ persists. This gives a scoped exact persistence/resolution dichotomy.

## 2. Spatial cut lower bound under arbitrary copy batching

Swapping two independent $t$-bit sources across a path of $L$ edges requires $t$ bits of $X$ and
$t$ bits of $Y$ to cross every one of the $L$ cuts. Summing bit-crossings over cuts gives total
bit-distance $\ge 2tL$, hence normalized per-copy bit-distance $\ge2L$ for every $t\ge1$ (checked
for $L=2,3,4$, $t=1,2,5$). Arbitrary joint encoding/batching cannot reduce this spatial cut cost.

## 3. Light-cone depth bound and cost-vector tradeoffs (1D radius-1 local circuit)

A target output depending on all $n$ input bits on an $n$-cycle with radius-1 local updates has
backward light-cone at most $2T+1$ sites after depth $T$; to cover all $n$ inputs it needs
$T\ge\lceil(n-1)/2\rceil$. A sequential parity sweep attains depth $n-1$ (for $n=3$ a one-step
radius-1 local XOR at the center reads all three inputs). For $n=3,5,7,9$ exact cost vectors:

| n | light-cone lower depth | sweep depth | sweep comm read bits | sweep bit-distance | sweep volume | star depth | star comm | star bit-distance | star volume |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 3 | 1 | 2 | 4 | 2 | 7 | 1 | 3 | 2 | 4 |
| 5 | 2 | 4 | 8 | 4 | 13 | 1 | 5 | 6 | 6 |
| 7 | 3 | 6 | 12 | 6 | 19 | 1 | 7 | 12 | 8 |
| 9 | 4 | 8 | 16 | 8 | 25 | 1 | 9 | 20 | 10 |

Cost conventions: the local sweep pays 2 comm read bits (incoming accumulator + local input) and
1 unit bit-distance per step, volume $n+2(n-1)$; the nonlocal star reads $n$ bits at the center at
depth 1, bit-distance is the sum of cycle distances from the target $\lfloor n^2/4\rfloor$, and
volume $n+1$. The star has lower depth/comm/volume but higher wirelength; the local sweep has
lower/equal bit-distance but higher depth/communication/volume — exact non-dominance tradeoff.
Exact optimal local CA depth for general $n$ between the light-cone lower and sweep upper remains
open; no claim is made for higher-dimensional or continuous spacetime.

## 4. Rule-150 finite rings

For $n=4,5,7$, the Rule-150 linear map $y_i=x_i\oplus x_{i-1}\oplus x_{i+1}$ is built as an exact
GF(2) matrix; powers are computed exactly (capped depth). $n=5,7$ matrices are invertible (ranks
5,7); row weights stay sparse (e.g. $n=5$ has order 3 with weights $3,3,1,3,3,\dots$; $n=7$
weights $3,3,5,3,5,5,1$) and never reach full support in the cap. For three layers the cost vector
is exact: comm $=3nd$ read bits, bit-distance $=2nd$, volume $=nd$, depth $=d$ (for $n=4,5,7$:
$(36,24,12),(45,30,15),(63,42,21)$). This is a bounded exact CA certificate; no all-$n$ period or
optimal depth claim is made here.

## 5. Batching resolves K4 non-spatial encoding, not spatial bounds

Exhaustive partition enumeration on four states confirms the constants-forbidden K4 t=1 minimum
product 32 versus lower product 16 (gap 1 bit). At t=2, four GF(4) projective directions give
four pairwise discrete partitions on 16 states with product $4^4=256=2^8$, attaining the lower
cost 8 bits. Thus batching removes the non-spatial K4 representation gap; by contrast the layout,
cut and light-cone bounds above survive independent-copy rearrangement. General arbitrary-cost
multi-dimensional locality/distributed-execution classification remains open.

No priority, quantum, relativity, biological or agency claim is made. Independent audit lane
recomputes the layouts, cut bound, light-cone vectors, Rule-150 matrices and K4 witnesses.
