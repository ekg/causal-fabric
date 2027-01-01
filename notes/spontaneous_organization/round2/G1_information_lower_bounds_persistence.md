# G1 — Information lower bounds and persistence: class-level capacity, projection loss and lossless premiums

*Round-2 Program G working note (G1). Governing vision: [`DIRECTION.md`](../../../DIRECTION.md);
Round-2 orientation: [`orientation.md`](orientation.md); operator directive:
[`OPERATOR_DIRECTIVE.md`](OPERATOR_DIRECTIVE.md). Artifacts:
`experiments/spontaneous_organization/round2/g_information_tensor/` (G1 files prefixed
`g1_`, `G1_README.md`, `test_g1_exact.py`, `verify_g1_results.py`, `data/g1_*.json`).*

## 0. Orientation record (AGENTS.md)

1. **Conceptual question from `DIRECTION.md`.** Under what conditions can an organization
   maintain and develop the causal fabric necessary for its own continued existence? This
   lane asks a minimal information/geometry question inside that programme: for a finite
   local realization represented by its reachable support relation, which structural
   quantities provide *lower bounds* on the number of residual distinctions that can survive
   declared local damage and be restored by local repair events, and which quantities are
   artifacts of the representation/coarse-graining frame?
2. **Alternatives and assumptions.** Apparent persistence can be explained by (a) local
   alphabet size, (b) raw code distance/Hamming redundancy, (c) correlation/projection loss,
   (d) tensor flattening rank, or (e) an external repair oracle. Assumptions declared: finite
   nonempty alphabets `Q_i`, finite support `E ⊆ ∏ Q_i`, exact Hamming geometry, deterministic
   damage maps, and state-feedback repair using one-site writes with a declared (known vs
   unknown) damage event. No global clock, metric, lattice, topology, probability or physical
   lift is assumed. Uniform-on-support entropy uses the committed Round-1 exact arithmetic.
3. **Advance, boundary or failure.** Advance: an exact capacity theorem for *class-level*
   persistence under single-site damage (`cc` of a Hamming damage graph), an exact
   tensor-product separation lemma for lossless box fibers, a representation/coarse-graining
   map showing capacity is not monotone under conditioning/union while `L_1` moves in the
   opposite direction, a non-monotone minimum-projection-loss census by capacity, and an
   exact finite lossless-vs-correlated premium that shifts the budget frontier for
   three-phase fibers. Boundary/counterexamples: TC, projection loss and flattening ranks
   all fail to predict capacity; the numeric premium is relative to the declared binary
   encoding class; unknown single-site overwrite requires radius-2 separation and changes
   the exact complexity table. Failure would have been a single scalar claimed to order
   persistence across frames.
4. **Avoiding count/checklist progress.** The finite exact certificates (census values,
   code tables, 153 grouped verifier checks, 9 pytest checks) are validation scaffolding,
   not the conceptual output. The conceptual point is the exact distinction between:
   (i) class-level damage-graph connectivity, (ii) relational correlation/projection-loss
   magnitude, (iii) tensor flattening geometry, and (iv) declared encoding-class resource
   cost.
5. **Unresolved and redirection.** This is a finite support/damage study, not a generative
   growth model. Open: exact capacity under bounded repair-word budgets and stochastic
   damage; a general proof or counterexample for the binary separated-fiber formula
   (`2^(n-3)` verified only `n≤6`); representation theory of capacity under arbitrary local
   channels; and coupling to endogenous topology/growth programmes. Concurrent G3 studies
   erasure survival/MPS ranks and repair-event cost; G1 is complementary and does not
   modify or depend on G3 files.

## 1. Framework (all finite and exact)

Let `E ⊆ ∏_{i=1}^n Q_i` be a nonempty support relation and `d_H(x,y)=#{i: x_i≠y_i}`.

- **Damage graphs.** For `k≥1`, `G_k(E)` has vertex set `E` and an edge `x--y` between
  distinct `x,y` iff `1 ≤ d_H(x,y) ≤ k`. Let `cc(G_k(E))` be its number of connected
  components.
- **Persistence capacity.** A *residual class* is a declared behavior class of states in
  `E`. Under a known single-site overwrite `D_{i,v}` (set site `i` to `v`) or a known
  single-site erasure (delete/observe `i`), two states collide iff `d_H(x,y)∈{0,1}`. Under an
  unknown single-site overwrite, the possible damaged states of `x` are its radius-1
  Hamming ball; two states' damaged-state sets intersect iff `d_H(x,y)≤2`.
- **Retention injectivity.** In the inherited Stage-1/2 operational framework
  (`manuscript_necessary_fabric.md` §4.1, Stage-2 policy-class addendum), if two
  distinguishable residual classes collapse under one damage map, no deterministic repair
  policy based only on the damaged state can restore both. Hence distinct classes must be
  separated by `d_H≥2` for known single-site damage and by `d_H≥3` for unknown single-site
  overwrite.
- **Lossless fiber.** A residual fiber is *lossless* when it is a single Cartesian box,
  i.e. `E_c = box(E_c) = ∏_i π_i(E_c)`, equivalently `L_1(E_c)=0` (Round-1 Lane G; lossless
  join, Aho–Beeri–Ullman 1979 pp.108–109). `L_r` and uniform-on-support `TC` are inherited
  exact definitions from Round-1 Lane G (`g_core.py` read-only; hashes in results).
- **Flattening rank.** `rk_S(E)` is the rank over `Q` of the 0/1 flattening of the support
  indicator tensor across a bipartition `S | S^c` (standard matrix rank; no physical tensor
  claim).

## 2. Exact results

### 2.1 Class-level persistence capacity = components of the damage graph (G1-C1)

**Theorem 1.** (a) For known single-site overwrite or known single-site erasure damage, the
maximum number of residual classes partitioning `E` such that every allowed damage map keeps
all classes separated is exactly `cc(G_1(E))`. (b) For an unknown single-site overwrite
event, the maximum is exactly `cc(G_2(E))`. (c) More generally known `k`-site overwrite
(any subset of at most `k` sites) has capacity `cc(G_k(E))`.

*Proof.* For (a), if `d_H(x,y)=1` differing at `i`, then `D_{i,v}(x)=D_{i,v}(y)` for every
`v` (and erasing `i` identifies them). By retention injectivity `x,y` must lie in the same
class; thus every class is a union of `G_1(E)` components, giving `R≤cc(G_1(E))`.
Conversely, label each component a distinct class. Distinct components contain no pair at
distance 1, so for every `i,v` the images `D_{i,v}(x),D_{i,v}(y)` of states in different
components differ; the damaged state therefore determines the class, and a state-feedback
policy that writes a chosen class representative coordinate by coordinate (≤`n` one-site
writes) repairs every damaged state. For (b), replace distance-1 collision by the exact
condition that radius-1 balls intersect iff `d_H(x,y)≤2`; the same argument gives
`cc(G_2(E))`. Part (c) is identical with collision iff `d_H(x,y)≤k`. ∎

Consequences verified in `data/g1_results.json`:

- Every full box (any nonempty product relation) has `cc(G_1)=cc(G_2)=1` and hence capacity
  1. Thus a single lossless product support cannot retain two distinguishable classes
  against even known single-site damage.
- Known vs unknown damage splits sharply: the even-parity code on `n` sites
  (`|E|=2^{n-1}`) has known capacity `2^{n-1}` (no pair at distance 1) but unknown capacity
  **1** for every `n=2..8` (even-parity pairs at distance 2 connect all codewords in
  `G_2`). Conversely the Hamming `[7,4,3]` code (`|E|=16`, `d=3`) has known and unknown
  capacity 16.
- On all 255 nonempty relations of `2×2×2`, the images of distinct `G_1` components under
  every `D_{i,v}` were checked pairwise disjoint (684 component-image pairs, 0 collisions);
  this is the constructive direction of Theorem 1(a).

### 2.2 Tensor-product separation lemma for lossless fibers (G1-C2)

**Lemma.** Let `A=∏ A_i`, `B=∏ B_i` be nonempty Cartesian boxes in the same product space.
Let `D={i: A_i∩B_i=∅}`. The minimum Hamming distance between `A` and `B` is
`|D|` if `D≠∅`, and is `1` for distinct boxes with `D=∅` (0 if `A=B`). Therefore, for
`k≥1`, boxes `A,B` have no cross pair at distance in `[1,k]` iff `|D|≥k+1`.

*Proof.* Every cross pair differs on every coordinate in `D`, so `d_H(x,y)≥|D|`; choosing
values in the (nonempty) intersections outside `D` attains `|D|` when `D≠∅`. If `D=∅` and
boxes are distinct, some coordinate has differing allowed values; choosing a common value
elsewhere and a differing value there gives distance 1. ∎

Thus two distinct lossless box fibers are separated for known single-site damage iff their
coordinate supports are disjoint in at least two coordinates; for unknown single-site
overwrite the threshold is at least three coordinates. Exhaustive check over all 27 boxes
of `2×2×2` (351 pairs) and 21 boxes of `3×2` (210 pairs), for `k=1,2`: 0 mismatches.

### 2.3 Projection loss is not a monotone predictor of capacity (G1-C3)

Exact minimum `L_1(E)` over all nonempty relations by capacity `cc(G_1(E))`:

| domain | min `L_1` by capacity |
|---|---|
| `2×2` | `{1:0, 2:2}` |
| `2×2×2` | `{1:0, 2:2, 3:5, 4:4}` |
| `2×2×2×2` (all 65,535 relations) | `{1:0, 2:2, 3:5, 4:4, 5:7, 6:10, 7:9, 8:8}` |
| `3×2×2` | `{1:0, 2:2, 3:5, 4:4}` |

The values are **non-monotone**: `min L_1` for capacity 3 is 5 while for capacity 4 it is 4;
at `2^4`, capacity 7 requires `L_1=9` while capacity 8 requires 8. Exact finite census only;
no general formula is claimed. Two general facts hold:

- `capacity ≥ 2 ⟹ L_1 ≥ 2`. `L_1=0` is a full box and connected. If `L_1=1` then
  `E=box(E)\{x}`; the Hamming graph of `box(E)` minus one point is still connected (a
  coordinate-change path between any two remaining points can avoid the single missing
  tuple), so `cc=1`.
- `capacity ≥ 2 ⟹ TC(E)>0` for the uniform-on-support law, because Round-1 G3 proved
  `TC(E)=0 iff E=box(E)` for uniform laws. The converse fails: the L-shape
  `{(0,0),(0,1),(1,0)}` has `L_1=1` and exact uniform `TC = log_2 3 − 4/3 ≈ 0.251629` bits
  but capacity 1; the connected 3×3 relation of 7 states has `L_1=2`, flattening rank 3,
  capacity 1. The parity family has `TC=1` bit, all cut flattening ranks 2, and exponential
  capacity `2^{n-1}`. A scalar correlation or rank neither bounds capacity from above nor
  gives a quantitative lower bound.

### 2.4 Representation and coarse-graining map (G1-C4)

Operations on supports and their effect on capacity `cc(G_1)` (all monotonicities proved for
every `k` via image-of-path arguments, except where marked finite census):

| operation | capacity `cc(G_k)` | projection loss `L_1` | flattening rank | evidence |
|---|---|---|---|---|
| coordinate/symbol bijection, site permutation | invariant | invariant | invariant | proof |
| surjective local quotient | non-increasing | non-increasing (Round-1 G1) | finite census: 0 increases (3→2, 63×6) | proof + census |
| coordinate marginalization | non-increasing | non-increasing (Round-1 G1) | finite census: 0 increases (3×2×2) | proof + census |
| conditioning/slice | **can increase** (1→2) | non-increasing (Round-1 G1) | submatrix non-increasing | explicit witness |
| coordinate duplication | non-decreasing | non-decreasing (Round-1 identity) | unchanged/duplicated | proof |
| residual union/merging | can increase or decrease | non-monotone (Round-1 G1) | — | census + witnesses |
| local bijections | invariant | invariant | invariant | proof |

Exact census numbers (in `g1_results.json`):

- Quotients `3→2` on all 63 nonempty `3×2` relations × 6 surjections: capacity increase 0,
  decrease 36, same 342.
- Marginalization `3×2×2 → 3×2` on all 4,095 nonempty relations: increase 0, decrease 1,214,
  same 2,881.
- Conditioning on `coord2=v` over all nonempty `2^3` relations: 480 slice cases, capacity
  increase 12, decrease 132, same 336. Witness:
  `E={(0,0,0),(0,0,1),(0,1,1),(1,1,1),(1,1,0)}` is connected (`capacity=1`, `L_1=3`);
  slice `coord3=0` gives `{(0,0,0),(1,1,0)}`, capacity 2 and `L_1=2`. Conditioning raises
  persistence capacity while lowering projection loss—opposite directions.
- Coordinate duplication over all 15 nonempty `2×2` relations: increase 7, decrease 0,
  same 8. Witness `{(0,0),(1,0)}` capacity 1 → duplicate coord 0 gives `{(0,0,0),(1,0,1)}`
  capacity 2; `L_1: 0→2`.
- Union over ordered pairs of nonempty `2×2` relations: increase 8, decrease 24, same 193.
  Increase witness `{(0,0)}∪{(1,1)}`: `1+1→2`; decrease witness
  `{(0,1),(1,0)}∪{(0,0)}`: `2→1`.

**Finiteness/locality reading.** Capacity is *not* invariant under the representation
operations that change reachable support; it is monotone in the information-losing direction
(quotients/marginalization cannot create persistence capacity), but conditioning can exploit
removed states to split components and raise capacity. `L_1` and `cc` can move in opposite
directions. This answers a Round-1 open question negatively for damage/repair: a damaged
marginalization can only lower `L_1` and capacity, while conditioning can raise capacity
while lowering `L_1`; support loss alone does not track persistence.

### 2.5 Three-phase correlation premium and the budget frontier (G1-C5)

Declared encoding class: binary sites `{0,1}^n`. Call a residual fiber a **three-phase fiber**
if it is Hamming-connected with at least 3 states; call it **lossless** if it is a Cartesian
box. Two exact binary observations:

- Every connected 3-state subset of `{0,1}^n` is a 2-coordinate L-shape (3 states, `L_1=1`,
  not a box).
- Every binary Cartesian box with at least 3 states has at least 4 states (box sizes are
  powers of 2). A 2×2 box has exactly 4 states and `L_1=0`.

For `R` pairwise Hamming-separated three-phase fibers on binary `n` sites, exact exhaustive
maximum-clique search over all L-shape and 2×2-box candidates gives the same maxima for
`n=2..6`: `1, 1, 2, 4, 8`. (An explicit parity-code construction on the `n−2` separator
coordinates attains `2^{n-3}` for `n≥3`; the general upper-bound formula is verified only
for `n≤6`, not claimed for arbitrary `n`.)

Exact `R=2`, `n=4` witnesses:

| witness | fiber size | total states | `cc(G_1)` | per-fiber `L_1` | global `L_1` | exact uniform TC |
|---|---:|---:|---:|---:|---:|---:|
| two L-shapes `{(0,0,00),(1,0,00),(0,1,00)}` ∪ same fixed `(1,1)` | 3 each | **6** | 2 | 1+1 | 10 | `log_2 6 − 4/3 ≈1.251629` bits |
| two 2×2 boxes `{0,1}²×00` ∪ `{0,1}²×11` | 4 each | **8** | 2 | 0+0 | 8 | exactly `1` bit (coordinate-balanced) |

The **correlation premium** is `4R − 3R = R` states for `R` three-phase fibers (lossless
minus unrestricted). On `n=4` binary sites the capability frontier by total reachable-state
budget `B` is:

- unrestricted: `min states R=1` is 3, `R=2` is 6; lossless: `R=1` is 4, `R=2` is 8.
- Hence at budgets `B=6` or `7`: unrestricted supports `R=2` persistent classes while
  lossless supports at most `R=1`; at `B=8` both support `R=2`; for `B≤5` no gap. This is a
  direct finite instance where the correlation premium controls organizational capability
  at fixed local-state budget.

Exact constructed family for `R=2..8` on `n=3+ceil(log_2 R)` sites achieves `3R` states
unrestricted and `4R` lossless, both capacity `R` (verified in results). The numeric premium
is **encoding-class relative**: with a ternary local alphabet a 3-state box exists (`q=3`
line), so the state-count premium vanishes; the qualitative box-separation threshold
(≥2 coordinate supports for known damage, ≥3 for unknown) remains. Both `R=2` `n=4`
witnesses have cross-class minimum distance 2 and therefore unknown-overwrite capacity 1;
known-damage capacity 2 does not transfer to unknown damage without extra separator
coordinates.

### 2.6 Causal realization complexity: known vs unknown damage and alphabet cost (G1-C6)

**Known single-site damage, binary sites.** `R` classes need pairwise distance ≥2; puncturing
any coordinate is injective on class representatives, so `R≤2^{n-1}` (the maximum
single-error-detecting code of Hamming 1950 §6 p.156 is `2^{n-1}`, attained by even parity).
Any `R`-subset of the even-parity code attains capacity `R`, giving exact
`n_min(R)=1+ceil(log_2 R)` for `R=1..16` (with `n=1` for `R=1`; verified).

**Unknown single-site overwrite, binary sites.** Radius-1 balls about distinct classes must
be disjoint, so representatives have pairwise distance ≥3 (single-error-correcting condition;
Hamming 1950 §5 p.155 Table V). Sphere packing gives `R(n+1)≤2^n` (Hamming 1950 §7
pp.157–158). Exact small `n_min`, with constructed codes verified in `g1_results.json`:

| `R` | exact `n_min` | witness | lower bound |
|---:|---:|---|---|
| 2 | 3 | repetition `{000,111}` (`d=3`) | `n=2`: `4/3<2` |
| 3 | 5 | 3-subset of `[5,2,3]` code | Hamming p.158: `n=4` max 2 |
| 4 | 5 | `[5,2,3]` code (`d=3`) | `n=4`: `16/5=3.2<4` |
| 8 | 6 | shortened `[6,3,3]` code from `[7,4,3]` | `n=5`: `32/6<8` |
| 16 | 7 | Hamming `[7,4,3]` code (`d=3`, 16 codewords; p.152–153 Table III) | `n=6`: `64/7<16` |

`[7,4,3]` exact data: size 16, min distance 3, `L_1=112`, all coordinate marginals balanced
so uniform `TC=3` bits exactly, cut ranks `(2,4,4,8,4,2)`; both known and unknown capacity
16. This separates tensor rank/TC/`L_1` magnitudes from capacity: parity has `TC=1`, cut ranks
2, capacity `2^{n-1}` (known) or 1 (unknown), while `[7,4,3]` has `TC=3`, ranks up to 8,
capacity 16.

**Alphabet-size resource geometry.** Declared cost model `sum_i |Q_i|` with `|Q_i|≥2`. For
`k=1` separated class representatives, puncturing any coordinate is injective; partitioning
by all coordinates except the largest alphabet gives the Singleton upper bound
`R ≤ (∏|Q_i|)/max_i|Q_i|`. Enumerating all alphabet-size multisets with sum ≤10 and
supplying explicit witnesses gives exact minimum sums for `R=1..16`:
`2,4,6,6,8,8,8,8,9,10,10,10,10,10,10,10`. The frontier is not binary-uniform: at `R=9`
ternary `(3,3,3)` (sum 9, mod-3 sum-zero code of size 9, pairwise distance ≥2) beats five
binary sites (sum 10, `(2,2,2,2,2)`). This is a finite exact resource tradeoff; no universal
cost law is claimed.

## 3. Relation to Round-1 G and concurrent G3

Round-1 Lane G established the `L_r` coarse-graining calculus, static premium trivialization,
exact uniform-TC decomposition/upper bound, and the nonconvex budget geometry of one
operational premium. G3 (concurrent, read-only) treats indicator-tensor flattening/MPS
blindness pairs, erasure survival, local repair-event complexity and the Singleton bound for
all-states-distinct erasure decodability.

G1 adds:

- a **class-level** persistence capacity theorem: multiple states per residual fiber are
  allowed, and persistence is governed by connectivity of the support in the damage graph,
  not by all states being uniquely decodable (G3's code distance condition is the special
  case of singleton classes);
- known single-site erasure/overwrite vs unknown single-site overwrite (distance-2 vs
  distance-3 separation; Hamming codes vs parity);
- an operation map (quotient/marginalization/conditioning/duplication/union) separating
  `cc`, `L_1`, `TC` and flattening-rank behavior; conditioning raises capacity while lowering
  `L_1`;
- the three-phase lossless-vs-correlated premium and its exact budget frontier at `n=4`;
- minimum projection loss by capacity (non-monotone census) and minimum alphabet-sum resource
  geometry including the `R=9` ternary advantage.

No exclusivity or novelty for standard coding/relational facts is claimed.

## 4. External literature (ledger: `data/g1_sources.json`)

Statuses and exact page/theorem labels:

- **R. W. Hamming (1950)**, *Error Detecting and Error Correcting Codes*, Bell System
  Technical Journal 29(2):147–160, DOI 10.1002/j.1538-7305.1950.tb00463.x.
  `primary_fetched` (Yale PDF URL in ledger). §5 p.155 Table V: distance 1 uniqueness,
  distance 2 single-error detection, distance 3 single-error correction. §6 p.156: maximum
  single-error-detecting code in the n-cube is `2^{n-1}`; equivalence under position
  interchange and bit complementation. §3 pp.152–153 Table III: 7-position
  single-error-correcting code has 16 symbols. §7 pp.157–158: sphere-packing bound
  `≤2^n/(n+1)`; p.158 n=4 has at most 2 code symbols. Used for distance thresholds, exact
  bounds and the `[7,4,3]` witness; no novelty claimed.
- **A. V. Aho, C. Beeri, J. D. Ullman (1979)**, *The Theory of Joins in Relational Data
  Bases (Extended Abstract)*, Proc. ACM SIGMOD 1979 pp.107–112. `primary_fetched`. §2
  pp.108–109 lossless join definition; Theorem 1 p.109 O(n^4) test; Corollary 1 p.110;
  §5 p.112 multivalued dependence and Theorem 4 p.112. Prior art for `L_1(E)=0 iff
  E=box(E)` (lossless join), used as the lossless-fiber criterion; no novelty claimed.
- **M. Eigen (1971)**, *Selforganization of Matter and the Evolution of Biological
  Macromolecules*, Die Naturwissenschaften 58(10):465–523. `primary_fetched`. §II.5 p.480
  and Table 8: single-digit recognition `q`, error-free copy probability `Q=q^ν` (Eq. 4),
  error expectation `ν(1-q)` (Eq. 1), stable-selection criterion `ν<ln σ_min/ln q` (Eq. 9)
  and limiting reproducibly maintainable information content `V_max` (Eq. 10). Conceptual
  prior art for persistence of encoded information under copying error; G1's results are
  deterministic finite-set counterparts, not an evolutionary-selection or biological claim.
- **Inherited committed Round-1 Lane G ledger** (`data/sources.json` sha256
  `9bd8bb7eb0e6d6b7e3ce02f7f17da36344e2ec590e327b3a883c8e865fa99373`, read-only):
  Watanabe (1960) `primary_metadata_only` plus dit secondary check; Tomassoli (2016) exact
  entropy/TC identities; Krakauer et al. (2020) information-theory-of-individuality framing;
  Rupe–Crutchfield (2018) local causal states; Oum (2005) cut-rank context; Markov–Shi
  (2008) tensor-network context. All used only as context/definitions; no load-bearing
  priority or physical claim.
- **Concurrent G3** (`G3_tensor_geometry_exact_examples.md`, sha256 recorded in results):
  independent read-only neighbour; G3's ledger records Singleton (1964) `primary_fetched`.
  G1 proves its Singleton-form bound directly and does not rely on G3's files.

## 5. Verification and nonclaims

Commands and observed results:

```
python3 experiments/spontaneous_organization/round2/g_information_tensor/g1_core.py
# g1_core self-check PASS
python3 experiments/spontaneous_organization/round2/g_information_tensor/g1_run_all.py
# writes data/g1_results.json (deterministic)
python3 experiments/spontaneous_organization/round2/g_information_tensor/verify_g1_results.py
# independent G1 recomputation PASS (153 grouped checks, 0 mismatches)
python3 -m pytest experiments/spontaneous_organization/round2/g_information_tensor/test_g1_exact.py -q
# 9 passed
```

**Nonclaims.** All statements are finite exact statements about declared support relations,
damage maps and one-site-write state-feedback repair. A damage-graph component is not a
physical object, causal state in a quantum sense, spacetime region or biological individual.
The numeric correlation premium is relative to the declared binary encoding class and
per-fiber box-lossless definition; with `q=3` a 3-state box exists. Hamming/Singleton bounds,
lossless joins, total correlation and tensor flattening rank are standard prior art; no
priority, complexity-hardness, physical, quantum, gravitational, agency or
evolutionary-selection claim is made.
