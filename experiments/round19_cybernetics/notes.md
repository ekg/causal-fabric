# Round-19 lane `round19_cybernetics` — exact interactive/feedback cybernetics, requisite variety and good-regulator conditions

Owner: `round19-cybernetics` · round 19 · claim prefix **`R19CYB-`** ·
owned paths: `experiments/round19_cybernetics/**` and
`tests/test_round19_cybernetics.py`.

Reproduce from the repository root:

```bash
python3 -m experiments.round19_cybernetics.run_all      # ~2 s; writes data/results.json + manifest.json
python3 -m pytest -q tests/test_round19_cybernetics.py
```

All central arithmetic is exact: Python `int`, finite sets/tuples, exact
enumerations, integer hitting numbers and SHA-256 over deterministic ASCII.
**No floating point, no RNG, no wall clock, no third-party import, no
sibling-lane import** (static AST scan in `run_all.py`, check `C11`).
Bounded scans certify only their declared caps (`CAPS`); no finite scan is
promoted to an asymptotic or all-`n` theorem. Sources were fetched with
`web_search`/`fetch_content`; exact URLs/DOIs/locators/quotes/caveats are in
`data/results.json["sources"]`.

---

## 0. Position: what this lane adds

`ROUND19_BRIEF.md` Section 1 fixes a finite deterministic spacetime network
model: a finite DAG of edge message maps `m_e: X -> A_e`, each identified with
its partition `ker(m_e)`, with exact source/vertex/output kernel-containment
conditions and capacities. The Round-19 necessary-organization goal asks how
that static partition-network model extends to **interactive, partially
observed, feedback control**, with exact necessary information/partition
conditions and precise finite versions of Ashby's requisite variety and the
Conant-Ashby good-regulator theorem.

This lane supplies:

1. A declared **finite deterministic interactive protocol model** with plant
   and controller/regulator interfaces, partial observations, interventions
   (actions), action-dependent observations, initial uncertainty, and
   **feedback resolved by finite time unrolling into a layered finite DAG** in
   the BRIEF partition-network class (`R19CYB-01`, `R19CYB-05`).
2. **Exact one-shot necessary/sufficient partition conditions** for a
   memoryless observation-based controller to realize a declared goal or exact
   input-output behavior, including the exact **transversal/hitting number**
   characterization and a Helly obstruction showing pairwise compatibility is
   not sufficient (`R19CYB-02`, `R19CYB-03`).
3. A precise **integer Ashby requisite-variety theorem** under Ashby's own
   injective-column hypothesis: `V_O * V_R_used >= V_D` for every deterministic
   strategy, tight equality witnesses, plus explicit counterexamples where the
   hypothesis or the converse fails (column collisions, restricted actuators,
   partial observation, action-dependent observations) (`R19CYB-03`,
   `R19CYB-04`, `R19CYB-07`).
4. A deterministic **good-regulator / model statement** with the exact demand
   incompatibility condition, what is and is not forced to be a "model", and
   the Conant-Ashby caveats recorded verbatim (`R19CYB-04`).
5. Exact **belief-state recursion** (necessary and sufficient over finite
   interaction trees), validated exhaustively, plus a **memory lower-bound
   lemma** and an explicit minimal-memory-2 example (`R19CYB-06`,
   `R19CYB-08`).
6. Exact **unknown-regime adaptation / internal-model cost** results: a
   64-model one-shot family census and an explicit two-model frame where no
   open-loop or memoryless policy works but a two-state adaptive controller
   does (`R19CYB-09`).
7. Bounded exact enumerations, explicit witnesses, resource signatures with
   exact class counts and `ceil_log2` integer bit bounds, and a machine
   ledger (`R19CYB-10`–`R19CYB-12`, `claims.tsv`, `data/results.json`).

---

## 1. Primary sources, exact provenance and caveats

Startup `web_search` response ids: `my1iyohfb0o28q` (Ashby/Conant-Ashby) and
`my1iylz39qpp7y` (partial observation/internal-model/POMDP). Additional
searches: `my1iz23et38cl9`, `my1j48uwvj243u`. Fetches:
`my1iysvdhsogqs`, `my1iyykrr6t2aa`, `my1iyrraoc8nad`, `my1izjojsi7c9u`,
`my1izhijkavd9y`, `my1j42zm546cob`.

| key | source | locator / URL / DOI | use and caveat |
|---|---|---|---|
| `ASHBY1956` | W. Ross Ashby, *An Introduction to Cybernetics*, Chapman & Hall, London, 1956 (second impression 1957) | Ch. 11 “Requisite Variety”, §§11/5, 11/7; `https://www.inist.org/Library/1956.Ashby.Introduction%20to%20Cybernetics.Chapman%20and%20Hall.pdf`, `https://physicsoflife.pl/bibliografia/books/Ashby-IntroToCybernetics.pdf` | Primary Law of Requisite Variety. Quote: “Only variety in R can force down the variety due to D; variety can destroy variety.” Finite table argument; §11/5 assumes distinct entries in each column (stated in ASHBY1958). |
| `ASHBY1958` | W. Ross Ashby, “Requisite variety and its implications for the control of complex systems”, *Cybernetica* 1(2), 83–99 | `https://pespmc1.vub.ac.be/books/AshbyReqVar.pdf` | Explicit hypotheses: “in which each column has all its elements different”; quotient bound `V_O >= V_D/V_R` and logarithmic form `V_O >= V_D - V_R`. Finite set-theoretic lower bound, not a guarantee of a regulator or of computability. |
| `CONANT_ASHBY1970` | R. C. Conant and W. R. Ashby, “Every good regulator of a system must be a model of that system”, *Int. J. Systems Science* 1(2), 89–97 | DOI `10.1080/00207727008920220`; `https://firstlaw.wordpress.com/wp-content/uploads/2011/10/goodregulator.pdf`; `https://www.theisticscience.com/papers/tree/BioRegulation/Conant-IJSS1970.pdf` | Theorem p. 95: “The simplest optimal regulator R of a reguland S produces events R which are related to the events S by a mapping h : S -> R.” Proof assumes `p(S)`, `p(R|S)`, minimises `H(Z)`. Caveats p. 96: not all optimal regulators are models (others unnecessarily complex); proof avoids `R,S,Z` input interrelation; `p(S)` assumed constant over the period (time-varying model if not). This lane proves a separate deterministic combinatorial analogue, not their entropy theorem. |
| `KLC1998` | L. P. Kaelbling, M. L. Littman, A. R. Cassandra, “Planning and acting in partially observable stochastic domains”, *Artificial Intelligence* 101(1–2), 99–134 | DOI `10.1016/S0004-3702(98)00023-X` | Related primary literature for belief states and finite-state controllers under partial observation. Stochastic POMDP/expected-reward setting; no stochastic result imported here. |
| `FW1976` | B. A. Francis and W. M. Wonham, “The internal model principle of control theory”, *Automatica* 12(5), 457–465 | DOI `10.1016/0005-1098(76)90006-6` | Related background for internal-model terminology. Continuous/linear transfer-function/asymptotic-stability setting; not derived or claimed here. |

Stored quote strings are whitespace-normalized ASCII transcriptions; their
SHA-256 hashes are in `data/results.json["sources"]["items"][*]["quote_sha256_ascii"]`.
All five primary URLs/DOIs are recorded; no sibling lane code or data was
imported.

---

## 2. Declared models

### 2.1 BRIEF base recovery

The BRIEF model in `ROUND19_BRIEF.md` §1 is the static finite network. This
lane keeps it verbatim as the target class: a behavior is a finite-set
deterministic map `F: X -> Y`; a finite spacetime network is a finite DAG with
edge messages `m_e: X -> A_e`, partition `ker(m_e)`, source/vertex/output
kernel-containment conditions and capacities `|image(m_e)| <= cap_e`.

A one-shot regulatory table `(D, A, Z, phi: D x A -> Z, goal G subset Z)` is
recovered as a depth-2 BRIEF network: boundary input `D`; source edge `obs:
D -> Y` (or a boundary input partition); controller vertex computing `a =
sigma(obs)`; plant/outcome vertex computing `z = phi(d,a)`; output boundary
decoding `G`. The source/vertex/output kernel conditions are exactly the
blockwise common-action condition of §3.1 below. This recovery is structural
(exact on all finite sets) and is additionally checked by the T=1 frame
equivalence enumeration (`2224/2224` agreements, §5.3).

### 2.2 Finite deterministic interaction frame

A frame is a tuple `(T, X, D, A, Y, X0, h0, delta, h, target)`:

- finite nonempty sets `X` (plant states), `D` (disturbances), `A` (actions),
  `Y` (observations), `X0 subset X` nonempty (initial uncertainty);
- horizon `T >= 1`;
- `h0: X -> Y` (initial observation), `delta: X x D x A -> X`
  (deterministic transition);
- `h: X x A -> Y` (observation after transition; `h(x,a)` may depend on the
  previous action `a` — **action-dependent observation**);
- `target subset X` (goal regulation), or a declared exact behavior `F: D^T ->
  Z` with output map `o: X -> Z`.

Semantics: actual `x_0 in X0` unknown; controller observes `y_0 = h0(x_0)`.
At round `t = 0..T-1` the controller emits `a_t`, the environment chooses a
disturbance `d_t in D`, the plant moves `x_{t+1} = delta(x_t,d_t,a_t)`, and
for `t+1 < T` the controller observes `y_{t+1} = h(x_{t+1},a_t)`. At `t=T`
the final state/output is read.

A **finite-state controller** is `(C, c0, alpha, beta)` with finite nonempty
`C`, `c0 in C`, `alpha: C x Y -> A`, `beta: C x Y -> C`. The special case
`|C|=1` is a **memoryless observation policy** `sigma: Y -> A`. An
**open-loop** schedule is a fixed action sequence `(a_0,...,a_{T-1})`
independent of observations (a declared clock/time resource). A **full
history strategy** maps observation histories `(y_0,...,y_t)` to actions.

### 2.3 Interactive protocols, admissible interaction trees, continuations

An **interactive protocol** is a declared plant frame plus a controller
strategy interface. Unrolling a protocol produces the **admissible
interaction tree**: depth `T`, root history `(y_0)`, each node branches over
all `d_t in D`; a node history is `(y_0,a_0,y_1,a_1,...,y_t)`; leaves carry
the final state/outcome. The **continuation tree** at a node is the subtree of
futures; `interaction_tree_report` in `core.py` records exact nodes, leaves,
distinct observation histories, reachable controller states, symbols used and
whether all leaves lie in `target` (probe: `7` nodes/`4` leaves/`4` accepted;
memory: `15` nodes/`8` leaves/`8` accepted).

---

## 3. Exact one-shot information/partition theory

### 3.1 Theorem R19CYB-02 (blockwise common-action condition)

Let `D, A, Z` be finite, `phi: D x A -> Z`, declared per-disturbance acceptance
sets `G_d subset Z` (a single goal `G` is `G_d = G`), and
`R_d = {a in A : phi(d,a) in G_d}`. Let `pi` be a declared observation
partition of `D`. A memoryless observation regulator `sigma: pi -> A` with
`phi(d, sigma(pi(d))) in G_d` for all `d` exists **iff**

```
for every block B of pi:   intersection_{d in B} R_d  is nonempty.
```

Proof: if `sigma` exists, `sigma(B)` lies in every `R_d` for `d in B`;
conversely choose one action from each nonempty intersection. This is exact
and decidable. Immediate corollaries:

- Full-information existence: `all R_d nonempty`.
- The **minimum number of admissible observation classes over all partitions**
  equals the **transversal/hitting number**
  `tau({R_d}) = min{|S| : S subset A, S intersect R_d nonempty for all d}`.
  (An admissible partition with blocks gives a hitting set by choosing one
  action per block; a hitting set `S` gives an admissible partition by
  assigning each `d` to an action in `S intersect R_d`.)
- `tau` is also the minimum response variety over all good full-access
  policies (`analyze_demand_lists.min_response_variety == tau` on all scanned
  tables).

**Pairwise incompatibility is not sufficient.** Define the incompatibility
graph on `D` with edge `{d,d'}` iff `R_d intersect R_{d'} = empty`. Every
admissible `pi` must separate every incompatible pair (each block is an
independent set), and every good policy `h` must satisfy `h(d) != h(d')` on
incompatible pairs. But pairwise compatibility does not imply a common action:
`phi = [[0,0,2],[2,0,0],[0,2,0]]` (`D=3, A=3, G={0}`) gives
`R = [{0,1},{1,2},{0,2}]`: all three pairs intersect, the triple intersection
is empty, `incompatibility_edges = []`, no single-block policy exists,
`tau = 2`, `full_policy_count = 8`, and `4` of the `5` partitions are
admissible (the trivial one is not). This is a genuine **Helly obstruction**:
the family of admissible action sets need not have Helly number 2.

### 3.2 Theorem R19CYB-03 (integer Ashby requisite variety)

Assume Ashby's **column-injectivity** condition: for every action `a in A`, the
map `d -> phi(d,a)` is injective on `D`. Let `h: D -> A` be **any** deterministic
strategy (full observation, partial observation, memoryless, adaptive policy
that happens to be a function of `d`; the inequality only uses the function
`h`). Put

```
V_D = |D|,   V_R = |image(h)|,   V_O = |{phi(d, h(d)) : d in D}|.
```

Then, exactly in integers,

```
V_O * V_R >= V_D,
equivalently   V_O >= ceil(V_D / V_R).
```

Proof: for a fixed outcome `z`, and each action `a in image(h)`, column
injectivity gives at most one `d` with `h(d)=a` and `phi(d,h(d))=z`; hence at
most `V_R` disturbances map to `z`. Summing over the `V_O` attained outcomes
gives `V_D <= V_O * V_R`. Since `log_2` is strictly increasing on positive
integers, this is equivalent to Ashby's logarithmic form
`log_2 V_O >= log_2 V_D - log_2 V_R`; this lane never evaluates floating-point
logarithms, and reports class counts plus exact `ceil_log2` integer bit bounds.

For a fixed goal `G` of size `g` (`G_d = G`), a good strategy has `V_O <= g`,
hence `g * V_R >= V_D`, i.e. `V_R >= ceil(V_D / g)` and `|A| >= ceil(V_D/g)`.
In particular for a singleton goal `g=1`: every used action can serve at most
one disturbance, so `h` is injective on `D`, `V_R = V_D`, `|A| >= V_D`, and any
observation partition must have at least `V_D` classes (discrete on `D`).

**Tight equality witness.** `D=4, A=2, Z=4, phi = [[0,3],[1,2],[2,0],[3,1]]`
with `G={0,1}` is column-injective; its unique good policy is
`h=(0,0,1,1)` with `R_d = [{0},{0},{1},{1}]`, `tau=2`, `V_O=2`, `V_R=2`, so
`V_O * V_R = 2*2 = 4 = D` exactly. The admissible observation partitions are
`[[0,1],[2,3]]`, `[[0],[1],[2,3]]`, `[[0,1],[2],[3]]` and the discrete one.

**Where it fails.**

- *Column injectivity dropped*: constant table `phi(d,a)=0` for `D=4, A=2,
  G={0}` gives `V_O=1`, `V_R=1`, product `1 < 4`. The bound is false without
  the hypothesis (Ashby 1958 states the hypothesis explicitly).
- *Actuator availability*: `phi = [[0,1],[2,3]]` (`D=2, A=2, G={0}`) is
  column-injective and satisfies the product bound for every strategy
  (`0` violations), yet `R_1 = empty`, so no good regulator exists. The bound
  is necessary, not sufficient.
- *Partial observation*: `phi = [[0,1],[1,0]]` (`D=2, A=2, G={0}`) is
  column-injective with `R_0={0}`, `R_1={1}` and full-information policy
  exists, but the trivial observation partition `(0,0)` fails the blockwise
  condition (`obs_trivial_ok=false`); only the discrete partition is
  admissible. The product bound still holds for the induced policy functions
  but does not encode the information-separation requirement.

**Exact behavior corollary.** For exact target behavior `F: D -> Z`, use
`G_d = {F(d)}`. Under column injectivity, exact realization gives
`V_O = |image(F)|`, so a necessary condition is
`|image(F)| * V_R >= V_D`. For the tight table above with `F=[0,1,0,1]`,
`|image(F)|=2`, unique policy `h=(0,0,1,1)`, `V_R=2`, product `4=D`. A rich
injective `F` can allow small `V_R`; a constant `F` with column-injective
`D=4`, `|A|=2` is impossible because at most two rows can be served.

### 3.3 Theorem R19CYB-04 (deterministic good-regulator / model statement)

Let `h: D -> A` be a deterministic policy (possibly factored through an
observation partition `pi`). `h` is good iff `h(d) in R_d` for all `d`. Then:

1. (Separation) Every good `h` satisfies `h(d) != h(d')` for every
   incompatibility edge `{d,d'}`; every observation partition of a good
   memoryless policy refines this separation requirement. If the demand lists
   `R_d` are pairwise disjoint, the incompatibility graph is complete, so `h`
   is injective on `D`, `pi` must be injective on `D`, and the regulator uses
   `V_R = V_D` responses.
2. (Converse / no universal model necessity) If all `R_d` share an action
   `a*`, the constant policy `h(d)=a*` is good and uses no information about
   `d` (`V_R=1`, `pi` trivial). More generally, policies may be non-injective
   whenever demands overlap; the condition is the exact list-intersection
   condition, not a universal internal-simulation requirement.
3. (Model reading) The map `h` is the precise finite analogue of Conant and
   Ashby's conclusion that the regulator's actions are “merely the system's
   actions as seen through a mapping `h`” subject to the goal condition
   `phi(d,h(d)) in G`. This is a **deterministic combinatorial analogue**, not
   a re-proof of the Conant-Ashby entropy theorem: their proof assumes a
   probability distribution `p(S)`, conditional law `p(R|S)` and minimises
   `H(Z)`; it explicitly notes that other optimal regulators can be
   unnecessarily complex and that the input interrelation of `R,S,Z` is left
   open. Here there is no probability, no `H(Z)`, and good policies can be
   multiple and non-injective; only the incompatibility separation is forced.

---

## 4. Interactive/feedback theory

### 4.1 Theorem R19CYB-06 (exact belief-state recursion)

For a frame with goal `target = G_X subset X`, define for belief `B subset X`
and action `a in A` the successor belief per possible next observation:

```
B_{a,y} = { delta(x,d,a) : x in B, d in D, h(delta(x,d,a),a) = y }.
```

Define `Win_0(B)` iff `B subset G_X`; for `r >= 1`,

```
Win_r(B)  iff  exists a in A such that for every y with B_{a,y} nonempty,
              Win_{r-1}(B_{a,y}).
Safe_r(B) = { a in A : the above holds }.
```

Initial observation `y_0` yields belief `B_0(y_0) = {x in X0 : h0(x)=y_0}`;
the controller can condition on `y_0`, so a horizon-`T` winning strategy exists
iff `Win_T(B_0(y_0))` holds for every possible initial observation `y_0`.

Proof by induction on `r`. (=>) The first action `a` of a winning strategy
must work for all possible current states `x in B` and all disturbances `d in
D`; after observing `y`, the controller's continuation strategy must win from
all states in `B_{a,y}` with `r-1` steps left. (<=) Choose the witnessing `a`;
after the actual next observation `y`, use the strategy guaranteed by
`Win_{r-1}(B_{a,y})`; only finitely many `y` occur, so finite choice suffices.
The recursion is exact and yields a finite decision tree strategy (memoryless
in the belief, but may require memory of the belief history; see §4.3).

**Validation.** `BeliefDP` agrees with brute-force full-history strategy
enumeration on all `4096` declared `T=2, X=D=A=Y=2` frames
(`4096/4096` agreements, `2352` wins), and with the blockwise common-action
criterion on all `2224` declared T=1 embedded frame/table/partition checks
(`2224/2224` agreements, `704` wins).

### 4.2 Theorem R19CYB-05 (time unrolling into a BRIEF finite DAG)

Let `Omega = X0 x D^T` be the finite global input. Given a finite-state
controller `R=(C,c0,alpha,beta)` (size `m`), define for each `omega = (x_0,
(d_0,...,d_{T-1})) in Omega` the time-slice message variables:

```
x_0 = x0, c_0 = c0, y_0 = h0(x_0), d_t = d_t(omega),
a_t = alpha(c_t, y_t),
c_{t+1} = beta(c_t, y_t),
x_{t+1} = delta(x_t, d_t, a_t),
y_{t+1} = h(x_{t+1}, a_t)   (t+1 < T),
z = o(x_T)                   (or identity output x_T).
```

The unrolled graph has source edges `x_0, c_0, d_t` (functions of the
boundary input `Omega`), local vertices for controller action
`(c_t,y_t) -> a_t`, controller memory `(c_t,y_t) -> c_{t+1}`, observation
`(x_{t+1},a_t) -> y_{t+1}`, plant transition `(x_t,d_t,a_t) -> x_{t+1}`,
and the output boundary `x_T -> z`. Edges go strictly forward in the declared
layers (`x0,c0,d_t` layer 0; `y0` layer 1; `a_t` layer `4t+2`; `x_{t+1}`
layer `4t+3`; `y_{t+1}` layer `4t+5`; `z` layer `4T+1`), so feedback edges are
replaced by acyclic time-lag edges between layers. For every vertex the
outgoing message is by construction a function of the joint incoming messages
(`ker(intersection incoming) subset ker(outgoing)`), the source messages are
functions of `Omega`, the output boundary is decodable from `x_T`, and exact
capacity `cap_e = class_count` holds. Conversely, any assignment satisfying the
declared controller/plant interface local maps defines a controller strategy
and a closed-loop run on `Omega`. The certificate checker verifies all these
conditions over the whole finite `Omega` (not merely by construction):

| example | `|Omega|` | vertices | edges | local kernel checks | source checks | output checks | capacity checks | DAG checks | sum class counts | sum `ceil_log2` bits | depth | failures |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| probe `T=2` (m=1) | 4 | 13 | 13 | 9 | 4 | 1 | 13 | 9 | 18 | 5 | 9 | 0 |
| memory `T=3` (m=2) | 8 | 18 | 18 | 13 | 5 | 1 | 18 | 13 | 26 | 8 | 13 | 0 |
| adaptation `T=2` (m=2, each model) | 4 | 13 | 13 | 9 | 4 | 1 | 13 | 9 | 15 | 2 | 9 | 0 |

The memory example edge class counts are, e.g., `a0:1,a1:1,a2:2,c0:1,c1:1,
c2:2,c3:1,d0:2,d1:2,d2:2,x0:1,x1:2,x2:2,x3:1,y0:1,y1:2,y2:1,z:1`; the probe
example has `a0:1,a1:2,c*:1,d0/d1:2,x0:1,x1:2,x2:1,y0:1,y1:2,z:1`. `ceil_log2`
is the declared exact integer bit bound, not a floating log.

### 4.3 Memory lower bound (Theorem R19CYB-06 corollary)

Let two reachable decision histories `H, H'` at the same time with remaining
steps `r` have beliefs `B_H, B_{H'}` and the same current observation `y`. If
a finite-state controller assigns them the same memory state `c`, then its
action `alpha(c,y)` must lie in `Safe_r(B_H) intersect Safe_r(B_{H'})`.
If this intersection is empty, the two histories cannot share a state with
the same current observation: distinct memory states are necessary.

In the memory example (`T=3, X=6, D=2, A=2, Y=2`, target `{5}`): the probe
reveals a hidden bit (`y_1 in {0,1}`); at round 2 the two hidden states `{3}`
and `{4}` both produce current observation `0`, while
`Safe_1({3}) = {0}` and `Safe_1({4}) = {1}`; intersection is empty. Exhaustive
enumeration: `0/4` memoryless policies win, `0/256` `m=1` controllers win,
`24/256` `m=2` controllers win, and `16/128` full-history strategies win.
Minimal controller memory is exactly `2`.

### 4.4 Action-dependent observation / feedback probe (R19CYB-07)

`probe` frame (`T=2, X=4, D=2, A=2, Y=2, X0={0}`, target `{3}`): no open-loop
action sequence works (`0`); one memoryless policy wins: `sigma = (0,1)`
(action `0` probes, action `1` corrects on observation `1`); `1` of `4`
memoryless policies wins. The successful controller's interaction tree has
`7` nodes, `4` leaves all in target (`4` disturbance words), `3` distinct
observation histories. The same dynamics and target with **observation forced
independent of the action** (constant zero) have no winning strategy
(`BeliefDP` says `win=false`; `0/4` memoryless policies win). A static one-shot
partition argument that reads the trivial pre-action observation partition on
disturbances (`[[0,1]]`) would reject the protocol, yet the action-dependent
2-round protocol succeeds: observation partitions in interactive protocols are
strategy/action dependent and must be evaluated along the interaction tree,
not fixed once in advance.

### 4.5 Unknown-regime adaptation / internal-model cost (R19CYB-09)

One-shot family census: models `(obs: D->Y, good: D x A -> bool)` with
`D=A=Y=2`: `64` models; `4032` ordered distinct pairs. Counts:
`both_individually_regulable = 992`; `common_policy_exists = 684`;
`both_individually_regulable_but_no_common_policy = 308` ordered pairs
(`154` unordered); `no_common_policy_with_identical_observation_map = 832`;
`both_individually_regulable_and_identical_obs_no_common = 100` ordered pairs
(`50` unordered). Witness: `obs=(0,0)` for both models, model 0 has
`good=[[0,1],[0,1]]` (`R_d={1}`), model 1 has `good=[[1,0],[1,0]]`
(`R_d={0}`): both individually regulable with observation `0`, but no common
policy can act differently for the same observation; an additional probe /
observation channel is necessary (identifiability).

Explicit two-model two-round frame (`T=2, X=4, D=2, A=3, Y=2, X0={0}`,
target `{3}`; action `0` probes, `1` corrects regime 0, `2` corrects regime
1; observation after probe reveals regime `0` or `1`): `0` common open-loop
sequences, `0/9` common memoryless policies, exactly **one** time-aware tree
`(a0=0, sigma_1(0)=1, sigma_1(1)=2)` works for both regimes, and `24/1296`
two-state controllers work jointly. Adaptation cost in this declared resource
signature: minimal controller states `2`, observation symbols `2`, action
symbols used `3` (probe + two corrections), horizon `2`. The unrolled DAG
certificates for both regimes pass (`0` failures, `Omega=4`, `13` vertices/edges,
`15` total edge classes, `2` `ceil_log2` bits).

---

## 5. Exact bounded enumeration ledger

### 5.1 One-shot table universes

| universe | tables scanned | column-injective | checks / strategy cases | exact outcome |
|---|---:|---:|---|---|
| `D=2,A=2,Z=2`, `G={0}` | 16 | 4 | `64` strategy cases, `0` Ashby violations, `12` equalities | all demand lists nonempty in `9/16`; `tau` histogram `{1:7, 2:2}`; sum of full policy counts `16` |
| `D=3,A=2,Z=3`, singleton goals | 729 | 36 | `108` col-inj goal cases, `864` strategy cases, `0` violations, `216` equalities | `0/108` column-injective goal cases have all demand lists nonempty (necessary action variety `|A|>=|D|` fails for `|A|=2<3`) |
| `D=3,A=3,Z=3`, `G={0}` | 19683 scanned; 216 col-inj | 216 | `5832` strategy cases, `0` violations, `792` equalities | `48/216` col-inj tables regulable; `168/216` have an empty demand list; `tau=3` for all `48`; admissible partition counts `{1:48}` (only discrete partition); `48` full-access policies exist |
| `D=3,A=3,Z=3`, `G={0,1}` | 19683 scanned; 216 col-inj | 216 | `5832` strategy cases, `0` violations, `792` equalities | `192/216` regulable; `24` empty-list; `tau=2` for all `192`; admissible partition counts `{3:144, 4:48}`; `48` Helly tables (pairwise compatible, no common action); `192` full-access policies exist |

The `D=3,A=3,Z=3` counts verify exact tightness of the integer Ashby bound
(`tau=3=ceil(3/1)` for singleton goal; `tau=2=ceil(3/2)` for size-2 goal) on
every column-injective regulable table in the universe, and exhibit the Helly
phenomenon on `48` tables.

### 5.2 Interactive frame universe (`T=2, X=D=A=Y=2, X0={0}, h0 const, target={0}`)

`4096` frames = all `256` transition tables × `16` observation tables.

- open-loop solvable: `2352`; memoryless stationary solvable: `2256`;
  full-history solvable: `2352`;
- `(open, memoryless, history)` cross-table: `111:2256`, `101:96`,
  `000:1744`; `open-not-memoryless = 96`; `memoryless-not-open = 0`;
  `history-not-open = 0`; `memoryless-not-history = 0`;
- belief DP agrees with brute-force history strategies on `4096/4096`
  (`2352` true);
- state-only observation frames `1024`, solvable `588`; action-dependent
  observation frames `3072`, solvable `1764`; action-dependent-solvable with
  no state-only `h'` (`4` candidate maps `X->Y`): `0`.

Interpretation: within this tiny `X=2` universe, feedback gives no strict
advantage over open-loop (and memoryless is weakly weaker than open-loop by
`96` frames). Strict feedback separation is witnessed outside it by the
explicit `X=4` probe frame (§4.4). We do not claim a general "`X=2` only"
theorem beyond this declared finite universe.

### 5.3 One-shot frame equivalence

Embedding a table `(phi, obs, goal)` into a `T=1` frame (`X = D tagged union
Z`, initial states tagged disturbances, horizon 1):
`64/64` agreements on `D=2,A=2,Z=2` × `2` partitions × `2` goals; `2160/2160`
agreements on the `216` column-injective `D=3,A=3,Z=3` tables × `5` set
partitions × `2` goals (`2224` checks total, `704` wins). This certifies the
BRIEF one-shot recovery and the belief-DP theorem simultaneously.

---

## 6. Honest limits, caveats and open problems

- **Bounded only.** All enumerations are capped by `CAPS`; finite agreement or
  violation counts are finite certificates, never asymptotic or all-`n`
  theorems.
- **No universal Ashby law.** The integer inequality proved here is a
  one-shot deterministic table bound under Ashby's explicit injective-column
  hypothesis. It is false without that hypothesis (constant table
  counterexample), it is a necessary not sufficient condition (restricted
  actuator and partial-observation counterexamples), and multi-round
  outcome-variety bounds without column injectivity/with adaptive observations
  are not claimed. Pairwise compatibility is not sufficient (Helly).
- **No re-proof of Conant-Ashby.** Their entropy/probability proof is not
  reproduced; this lane establishes a separate deterministic combinatorial
  analogue and records their caveats (non-simple optimal regulators,
  unresolved input interrelation, `p(S)` assumption).
- **No internal-model-principle or POMDP import.** Francis-Wonham and
  Kaelbling-Littman-Cassandra are cited as different settings (continuous
  linear control; stochastic POMDPs); no theorem from them is claimed.
- **Exact arithmetic.** No floating-point log2/entropy values are computed;
  integer class counts and `ceil_log2` bit bounds are reported. A scalar real
  `log2` is not lane evidence.
- **No overclaim.** No biological/agency/physics/quantum/general-intelligence/
  P-vs-NP/omega/completed-theory claim is made. Open problems: general exact
  multi-round outcome-variety inequalities when columns collide or observations
  are action-dependent (strategy-dependent list-coloring/hitting); all-`n`
  minimal memory/observation bounds; stochastic/adaptive/expected-cost
  variants; decentralized multi-regulator protocols; continuous/infinite
  state/action extensions.

---

## 7. Machine ledger and files

- `core.py`: exact helpers, one-shot demand/hitting/list-coloring analysis,
  frame simulation, finite-state controller enumeration, belief DP, interaction
  tree report, time unrolling/certification.
- `sections.py`: declared caps, primary sources, one-shot/interactive
  certificates, bounded enumerations, limits.
- `run_all.py`: deterministic runner; writes `data/results.json` and
  `manifest.json`; 12 checks, 0 failures; AST discipline scan.
- `claims.tsv`: `R19CYB-01`–`R19CYB-12`.
- `data/results.json`: all exact certificates and enumerations.
- `manifest.json`: hashes of owned sources/results and theorem index.
- `tests/test_round19_cybernetics.py`: deterministic checks of manifest hashes,
  determinism, exact recomputation of key certificates and AST discipline.

No sibling-lane paths, root docs, `tools/`, `claims.tsv` root, or `notes/` were
modified.
