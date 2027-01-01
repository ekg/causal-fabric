# D3 — Infinite families of organizational depth and necessary self-maintenance

*Round 2, Program D (Organizational necessity), D3 note. Additive only; only
this note and `experiments/spontaneous_organization/round2/d_organizational_necessity/depth_families.py`
were written. Mandatory reads completed in full before analysis: `AGENTS.md`,
`DIRECTION.md`, `AUTONOMOUS_ORGANIZATION_AGENDA.md`,
`manuscript_necessary_fabric.md`, `notes/spontaneous_organization/round2/orientation.md`,
`notes/spontaneous_organization/round2/OPERATOR_DIRECTIVE.md`. Governing
vision: `DIRECTION.md`. No physical, quantum, gravitational, agency,
evolutionary-selection, or novelty claim is made.*

**Status vocabulary used below.** `[theorem]` = proved for the stated model
class; `[finite exact]` = exact finite enumeration/proof by exhaustive check of
a declared finite class; `[counterexample]` = exact witness delimiting a
definition or claim; `[boundary]` = scope/representation limitation;
`[open]` = unresolved. No calibration, discovery, probability, or typicality
claim is made: all worlds here are deterministic and only single-site damage
closure is used. No global clock is posited; "time" is word length (event
cost). Verification is scaffolding, not conceptual progress.

## Report (≤250 words)

Program D asks for minimal self-maintaining organizations and infinite families
of increasing organizational depth. I define a finite maintenance world
(one-site-write guarded repair events plus single-site damage), single-damage
self-maintenance `SM(A)`, operational repair necessity `Nec_A(v)` (no repair
inside `A\{u}`), and essential-support depth `ESD(A)` = longest directed path
in the SCC condensation of `u -> v` with `u in Nec_A(v)`. The catalyst chain
`C_k` has `ESD = k`; its exact flat fork `F_k` has `ESD = 1` while sharing site
count, event count, damage count, state-space size, one-event single-damage
repair, and shortest assembly length `k` (`C_k` has one legal order; `F_k` has
`k!`). So depth is causal-order/necessity height, not site/event/word counts.
In the single-guard monotone class, `ESD` equals the height of the guard-graph
condensation (proved; exhaustively checked on all 64 and 4,096 worlds for n=3,
4). Consequences: depth 0 without guarded cross-site reads; depth `k` requires
at least `k+1` sites (tight with a guard-free base); finite worlds have bounded
depth. Counterexamples:
a one-site serial counter has repair length `k` but depth 0; nested-SM
inclusion height assigns fork depth `k`; layered ablation depth is inflated to
at least `m-1` by bundling independent cores while `ESD=1`; OR-guards make
union-graph height 3 vs operational `ESD=1`. An infinite limit `C_∞` has unbounded depth
and no uniform finite repair budget. The core is a supplied seed, not generated;
no lift claimed.

---

## 0. Orientation record (AGENTS.md requirement)

1. **Conceptual question from `DIRECTION.md`.** The question is what
   organization is *necessary* for its own continuation: can maintenance be
   stratified into layers that are operationally required for one another, and
   can the number of such layers grow without bound in a way that is not
   merely a count of sites, events, or activity? This addresses `DIRECTION.md`
   "Necessary structure and existence" and "Necessary organization" (Cutting
   direction 2), and the operator's Round-2 question, "Under what conditions
   can an organization maintain and develop the causal fabric necessary for its
   own continued existence?" It also answers `orientation.md` §5's explicit
   open item: "minimal self-maintaining causal organizations and infinite
   families of increasing organizational depth."
2. **Alternative explanations, competing formulations, assumptions.** Apparent
   depth can be explained by (i) nesting of self-maintaining sets without any
   maintenance dependence (COT organizations form inclusion lattices; RAF
   subRAFs form inclusion posets; SDAS trophic tiers are activation/scaffolding
   orders); (ii) mere size/activity (more sites, events, or damage actions);
   (iii) repair-word length or state-value serial iteration (a single counter);
   (iv) state-space cardinality; (v) algorithmic/computational depth
   (Bennett's logical depth); or (vi) a success predicate or label naming the
   layers. The declared model class is finite deterministic one-site-write
   maintenance worlds with binary sites, monotone guarded repair events, and
   single-site damage (defined in §1). Depth is defined recursively from
   declared damages, events, and an explicit organization profile `A` all
   active; it is relative to the declared site/event/damage interface. No
   exogenous scheduler, probability law, fair schedule, spatial lattice,
   metric, or physical lift is assumed. The base core of `C_k` is a supplied
   initial condition (D4's F8 caution), not an autonomous origin.
3. **What counts as advance, boundary result, failure.** Advance: an
   operational, non-tautological definition of maintenance depth; exact
   infinite families with proved depth; matched-count separation from
   site/event/state/repair-length measures; a class-level characterization
   theorem; and exact counterexamples delimiting naive nested-SM, layered-
   ablation, union-graph, and repair-length definitions. Boundary results
   include finite-depth obstructions and the OR-guard, bundling, serial-counter,
   external-repair, and infinite-limit cases. Failure would be treating a
   nested inclusion chain, a site/event count, a serial repair length, or a
   label-supplied success predicate as organizational depth, or claiming
   spontaneous formation or physical content.
4. **Avoiding count/checklist progress.** The script verifies exact finite
   identities and exhaustive small classes, but those counts are not the
   contribution. The contribution is the distinction between inclusion height,
   repair length, event counts, and *operational essential-support chain
   height*, witnessed by families with identical counts and different depths,
   plus the negative results showing where natural layer definitions fail.
   Theorem counts, assertion counts, and verification hashes are scaffolding.
5. **Unresolved and redirection.** Open: depth for stochastic/fair/typical
   maintenance; set-level (hypergraph/AND-OR) depth for OR-guards; roles not
   tied to sites (tokens, observables, coarse-graining); representation-
   invariant depth; depth under adaptive/generated connectivity; the relation
   between maintenance depth, extension depth (D4), persistence, and cumulative
   capability; and whether unbounded depth in a homogeneous rootless world
   (without a supplied core) is possible. Findings redirect D3 from a single
   invariant toward interface-relative and class-level characterizations.

---

## 1. Formal definitions

A **finite maintenance world** is a triple `W = (V, E, D)` (with the binary
alphabet declared; higher local alphabets appear only in the serial-counter
boundary):

- `V` is a finite nonempty set of sites; a state is `x : V -> {0,1}`. For
  `A ⊆ V`, `x` is `A`-active if `x_u = 1` for all `u ∈ A`.
- Each event `e ∈ E` has one **write site** `w(e) ∈ V` and a **guard**
  `G(e) ⊆ V \ {w(e)}`. It is enabled at `x` iff `x_{w(e)} = 0` and
  `x_u = 1` for all `u ∈ G(e)`; its action is `x_{w(e)} := 1`. This is the
  monotone guarded-repair (MGR) discipline: every event writes exactly one
  site, and no event writes 0. No global clock or state ordering is used.
- `D` is a finite set of **damages**; each `d_v ∈ D` writes one site `v` to 0
  when it is active (single-site damage).
- Histories are finite words over `E`; word length is the declared event cost.
- For nonempty `A ⊆ V`, the **induced world** `W|_A` retains events with
  `w(e) ∈ A` and `G(e) ⊆ A` and damages with site in `A`. The target profile
  for `A` is the all-`A`-active state (in the families below, the organization
  profile is simply "all declared sites active"; no predicate names layers).

**Definition 1.1 (single-damage self-maintenance, SM).** For nonempty
`A ⊆ V`, `SM(A)` holds iff for every `v ∈ A`, the state with `A \ {v}` active
and `v` inactive can reach the all-`A`-active state by a finite legal word in
`W|_A`. (`SM` is per-damage existential closure, matching the round-1
one-damage repair profile; it is not a stochastic or fair-schedule claim.)

**Definition 1.2 (operational repair necessity).** For `A` with `SM(A)` and
`v ∈ A`, define
`Nec_A(v) = { u ∈ A \ {v} : damage to v is not repairable in W|_{A \ {u}} }`,
where the target is all sites of `A \ {u}` active (equivalently: no repair word
internal to `A` avoids reading/writing `u`). This is an intervention/ablation
definition, not a co-occurrence or label definition.

**Definition 1.3 (essential-support depth, ESD).** For `A` with `SM(A)`, let
`H_A` be the directed graph on `A` with edge `u -> v` whenever
`u ∈ Nec_A(v)`. Let `D_A` be the condensation of `H_A` (strongly connected
components collapsed to a DAG). Define `ESD(A)` as the maximum number of
edges on a directed path in `D_A`; if the condensation has one component with
no inter-component edges, `ESD = 0`. For a world with a designated SM
organization `A`, depth is
`ESD(A)`; `depth(W) = max_{A: SM(A)} ESD(A)` where needed. Cycles of mutual
necessity (e.g. a two-site core) are collapsed to one level, so `ESD` counts
strictly ascending support layers, not rotations within a mutual core.

**Definition 1.4 (layered ablation depth, LAD; comparison object).** A layered
maintenance structure of depth `k` is a sequence `(L_0, ..., L_k)` of pairwise
disjoint nonempty site sets such that, with `U_i = L_0 ∪ ... ∪ L_i`,
`SM(U_i)` holds for all `i`, and `U_{i+1} \ L_i` is not SM for all `i < k`.
`LAD(W)` is the maximum `k` (or `0` if only single-layer structures exist).
This is the natural formalization of "nested self-maintaining sets with
ablation necessity" (cf. Team-2 nested M-sets/repair depth in round 1).

**Definition 1.5 (naive nested-SM height; comparison object).** The maximum
`k` such that there are nonempty `A_0 ⊊ A_1 ⊊ ... ⊊ A_k` with all `A_i` SM;
no necessity is required.

**Definition 1.6 (extension/activation depth; D4-aligned).** For a declared
initial state and target, the length of a shortest/forced chain of roles where
each role is required to reach the next within a matched budget (D4 §6). D3
computes this only for the seeded variants and keeps it separate from `ESD`.

---

## 2. Exact infinite family: catalyst chains and flat forks

### 2.1 Catalyst-chain world `C_k`

For `k >= 1`, let `V = {c_0, c_1, s_1, ..., s_k}` (`|V| = k+2`). Events:

- `r_{c0}`: guard `{c_1}`, write `c_0`;
- `r_{c1}`: guard `{c_0}`, write `c_1`;
- `r_{s1}`: guard `{c_0}`, write `s_1`;
- `r_{si}` for `i >= 2`: guard `{s_{i-1}}`, write `s_i`.

Damages: `d_v` for every `v ∈ V` (set `v` to 0). The organization profile is
all sites active. The core `{c_0,c_1}` is mutually repairing; each higher site
is repaired by one event reading its immediate predecessor. In the seeded
variant, `c_0 = c_1 = 1` and `s_i = 0` is the declared initial state (the core
is supplied); from all-zero no event is enabled.

**Lemma 2.1 `[theorem]` (SM subsets of `C_k`).** For every `k >= 1`, the
nonempty SM subsets of `C_k` are exactly
`U_j = {c_0,c_1,s_1,...,s_j}`, `j = 0,...,k`. Hence there are `k+1` SM subsets,
the inclusion-minimal SM organization is the core `U_0 = {c_0,c_1}`, and the SM
lattice is a chain.

*Proof.* (`<=`) For `U_j`, damage `c_0` is repaired by `r_{c0}` (guard
`c_1 = 1`), damage `c_1` by `r_{c1}`, and damage `s_i` (`i <= j`) by `r_{si}`
(guard predecessor active). So `SM(U_j)`. (`=>`) Let `A` be SM. If `c_0 ∈ A`
and `c_1 ∉ A`, then damage to `c_0` is unrepairable in `A` because `r_{c0}` is
the only event writing `c_0` and its guard `c_1` is absent; contradiction;
symmetrically `c_1 ∈ A => c_0 ∈ A`. If `s_i ∈ A` and `s_{i-1} ∉ A` (with
`s_0 := c_0`), damage to `s_i` is unrepairable because `r_{si}` is the only
event writing `s_i`; contradiction. Thus any nonempty SM set is downward closed
and contains both core sites, so it is some `U_j`. ∎

**Lemma 2.2 `[theorem]` (depth of `C_k`).** For every `k >= 1`,
`ESD(C_k) = LAD(C_k) = k`.

*Proof.* (ESD). For the full organization `V`: `Nec_V(s_1) = {c_0}`,
`Nec_V(s_i) = {s_{i-1}}` for `i >= 2`, and `Nec_V(c_0) = {c_1}`,
`Nec_V(c_1) = {c_0}`. Indeed the only writer of `s_i` is `r_{si}` with its
single guard, and the only writers of the core sites are the mutual events; a
repair word avoiding the guard site cannot write the damaged site, while the
one-event repair avoids every other site. Thus `H_V` consists of the 2-cycle
`c_0 <-> c_1` (one SCC) plus the path `{c_0,c_1} -> s_1 -> ... -> s_k`. The
condensation is a DAG path with `k` edges, so `ESD(V) = k`. Every SM set is
one of the `U_j` (Lemma 2.1), and the same computation restricted to `U_j`
gives `ESD(U_j) = j`; hence the maximum is `k`. (LAD). Layers `L_0 = {c_0,c_1}`, `L_i = {s_i}` (`1 <= i <= k`) are
valid: every union `U_i` is SM by Lemma 2.1, and for `i = 0`,
`U_1 \ L_0 = {s_1}` is not SM, while for `i >= 1`,
`U_{i+1} \ L_i = U_{i-1} ∪ {s_{i+1}}` is not SM by Lemma 2.1 (it contains
`s_{i+1}` without `s_i`). Hence `LAD >= k`. Conversely, every `U_i` in a
layered structure is one of the `k+1` nested sets `U_0 ⊊ ... ⊊ U_k`, so a
strictly increasing sequence of SM unions has at most `k+1` members; depth
(the number of layers minus 1) is at most `k`. ∎

**Seeded activation/extension depth `[theorem]`.** From the seeded state
(core active, all `s_i = 0`), the unique shortest word reaching all-active is
`r_{s1} r_{s2} ... r_{sk}`: initially only `r_{s1}` is enabled among the high
repair events; after it, only `r_{s2}`, and so on. Length is `k` and the number
of legal shortest words is `1`. In the extension-chain sense (D4), each `s_i`
is required to reach `s_{i+1}`: in `W` with site `s_i` removed (and its
events), no event writes `s_{i+1}`, so `s_{i+1}` stays 0. This is activation
and single-damage maintenance necessity conditional on the supplied core; it is
not an autonomous-generation claim (the all-zero state enables nothing).

### 2.2 Flat fork `F_k` and the matched-count separation

Let `F_k` have the same sites, core events, damages, and state space as `C_k`,
but replace every higher guard by the core site `c_0`: `r_{si}` has guard
`{c_0}` for all `i = 1,...,k`.

**Lemma 2.3 `[theorem]` (fork).** For every `k >= 1`:
- the nonempty SM subsets of `F_k` are exactly `{c_0,c_1} ∪ B` for
  `B ⊆ {s_1,...,s_k}` (so there are `2^k` SM subsets);
- `ESD(F_k) = LAD(F_k) = 1`; a depth-2 layered structure is impossible: after
  the SM base layer `L_0` (which contains the core), a third layer `L_2`
  consists only of `s`-sites, so `U_2 \ L_1 = L_0 ∪ L_2` is core plus
  `s`-sites and hence SM;
- the SM lattice is the Boolean lattice of subsets of high sites over a fixed
  core; its naive nested-SM height is `k`, the same as `C_k`.

*Proof.* (SM) The core is mutual; every `s_i` has only `r_{si}` requiring
`c_0`. Thus an SM set must contain both core sites (same argument as Lemma
2.1) and then any set of `s`-sites is repairable in one event from the core.
(ESD) `Nec(s_i) = {c_0}`, `Nec(c_0) = {c_1}`, `Nec(c_1) = {c_0}`; `H` is the
core SCC with edges to isolated `s_i`; condensation height 1. (LAD) Layer
`L_0 = {c_0,c_1}`, `L_1 = {s_1,...,s_k}` is valid (`L_1` is not SM), so
`LAD >= 1`. For depth `>= 2`, let `L_0, L_1, L_2` be the first three layers.
`L_0` is SM, hence contains the core; `L_2` is disjoint from `L_0` and
therefore consists only of `s`-sites; `U_2 \ L_1 = L_0 ∪ L_2` contains the core
and some `s`-sites, hence is SM, contradicting the necessity condition at
`i = 1`. So `LAD = 1`. (Naive height) the SM sets `{core} ∪ B` form a Boolean
lattice; a chain adding one `s_i` at a time has `k+1` members, so naive height
is `k`. ∎

**Proposition 2.4 `[theorem]` (non-reducibility by counts).** For every
`k >= 1`, `C_k` and `F_k` have identical:
- site count `|V| = k+2`, event count `|E| = k+2`, damage count `|D| = k+2`,
  state-space cardinality `2^{k+2}`;
- every event writes one site and reads one guard site; every single-site
  damage is repairable by exactly one event (minimum and maximum repair word
  length 1);
- shortest seeded assembly/activation word length `k`, and shortest full
  high-site collapse repair length `k` (core intact, all `s_i` inactive).

Yet `ESD(C_k) = k` while `ESD(F_k) = 1` (and `LAD(C_k)=k`, `LAD(F_k)=1`). The
number of legal shortest words differs (`1` vs `k!`), and the height of the
causal event poset under operational enabled-occurrence dependence is `k` vs
`1` (in `C_k`, `r_{si}` writes `s_i` and `r_{s(i+1)}` reads `s_i`, so the two
orders are not both legal; in `F_k`, all higher repairs read `c_0` and write
distinct sites, so they commute and are independent). Hence no function of the
listed site/event/damage/state/repair-length counts determines organizational
depth. `[finite exact]` The script checks these identities for `k=1..6`.

**Inert padding and external repair `[counterexample]`.** Adding `pad`
guard-free inert sites/events to `C_k` changes `|V|` and `|E|` but not `ESD`
(script checks `k=3,4` with `pad=1,3`, `ESD` remains `k`). Adding a guard-free
repair event for every site of `C_k` makes every nonempty subset SM, empties
every `Nec`, and collapses `ESD` to 0 (script checks `k=1..4`). Thus depth is
not a monotone function of vocabulary size and is relative to the declared
event/damage alphabet: an unconditional external repair interface removes
necessity. This is the intervention-relative analogue of D4's class-level vs
world-level and interface conditions; no intrinsic label-based necessity is
claimed.

---

## 3. Class-level characterization and obstructions

### 3.1 Single-guard MGR theorem

**Theorem 3.1 `[theorem]` (dependency-height characterization).** Let `W` be a
finite maintenance world in which every site `v ∈ V` has exactly one repair
event `r_v`, with guard `P(v) ⊆ V \ {v}`, and suppose `D` contains the
single-site damage `d_v` for each `v` (no other events or damages). For every
nonempty `A ⊆ V`:
1. `SM(A)` holds iff `A` is predecessor-closed: `P(v) ⊆ A` for all `v ∈ A`.
2. If `SM(A)`, then `Nec_A(v) = P(v)` for every `v ∈ A`, and `ESD(A)` equals
   the maximum number of edges on a directed path in the condensation of the
   guard digraph `G_A = (A, { u -> v : u ∈ P(v) })`.
3. Consequently `ESD(A) <= |A|-1 <= |V|-1`, so any depth-`k` condensation path
   requires at least `k+1` distinct sites. If every `P(v) = ∅`, then every
   nonempty `A` is SM and `ESD = 0`: depth > 0 requires at least one guarded
   cross-site read dependence.
4. The balanced full binary AND-tree `T_k` has `n = 2^{k+1}-1` sites and
   `ESD = k = log2(n+1)-1`: depth can grow logarithmically in site count.
   Together with `C_k` (`n = k+2`, depth `k`) and `F_k` (depth 1 for unbounded
   `n`), site count does not determine depth; the only universal finite bound
   in this class is `ESD <= n-1` (tight with a guard-free base).

*Proof.* (1) If `A` is predecessor-closed, after damage `d_v` all sites in
`A \ {v}` are active, so `r_v` is enabled (its guard `P(v) ⊆ A` is active)
and restores `v` in one event; hence SM. Conversely, if `u ∈ P(v) \ A`, then
`r_v` is the unique event writing `v` and requires `u`; no word internal to `A`
can write `v`, so damage `d_v` is unrepairable; not SM. (2) In state `A` with
only `v` inactive, the unique writer `r_v` repairs `v`; if `u ∈ P(v)`, no
repair avoiding `u` is possible; if `u ∉ P(v)`, `r_v` itself avoids `u`.
Thus `Nec_A(v) = P(v)`, and `H_A = G_A`. (3) A condensation DAG on at most
`|A|` components has longest path at most `|A|-1`; a path of `k` edges visits
`k+1` distinct components, hence at least `k+1` distinct sites. Empty guards
make every `A` closed and `Nec_A(v)=∅`. (4) `T_k` (level 0: `2^k` guard-free
bases; level `j >= 1`: `2^{k-j}` sites each guarding two distinct children
from level `j-1`) has guard digraph a tree of height `k`, so (2) gives
`ESD(T_k)=k`; its site count is `2^{k+1}-1`. Replacing each guard-free base by
a two-site mutual core removes guard-free events and still leaves
`Θ(2^k)` sites. ∎

**Exact finite confirmation `[finite exact]`.** The script exhaustively
enumerates all `4^3 = 64` single-guard worlds on `n=3` sites and all
`8^4 = 4096` on `n=4` sites, checks the `SM(A)` characterization on all
nonempty subsets, and compares operational `ESD(A)` with the condensation
height for every SM subset: `0` mismatches in both (64 + 4096 worlds). This is
finite confirmation of the proved class theorem, not evidence for an
asymptotic claim beyond it.

### 3.2 OR-guards break the single-edge graph `[counterexample]`

Suppose a site may have alternative repair pathways. Let `V = {c,a,b,d}` with
events: `r_c` guard `∅`; `r_a` guard `{c}`; `r_b^a` guard `{a}`; `r_b^c`
guard `{c}`; `r_d` guard `{b}`; single-site damages. Full `V` is SM. The
union-of-all-guards digraph has edges `c->a`, `a->b`, `c->b`, `b->d` and height
`3`. Operational `Nec` is: `Nec(c)=∅`, `Nec(a)={c}`, `Nec(b)=∅` (avoid `a`
via `r_b^c`; avoid `c` via `r_b^a`; `a` and `c` are individually inessential,
although `{a,c}` is a set cut), `Nec(d)={b}`. Hence operational `ESD = 1`,
not 3. `[finite exact]` verified by the script. The single-edge theorem does
not generalize to OR-guards; the correct object there is a set-level
(minimal-cut/hypergraph or AND-OR) depth, which D3 leaves `[open]`.

### 3.3 Minimal and zero-depth organizations

- `C_k` and `F_k`: the unique inclusion-minimal SM organization is the
  two-site core `{c_0,c_1}`; a one-site SM core is impossible in these worlds
  without a guard-free repair event.
- `I_m` (`m` disjoint mutual two-site cores): SM subsets are all `2^m-1`
  nonempty unions of cores; `ESD = LAD = 0`; naive nested-SM height is `m-1`.
  So a flat collection of independent autonomous organizations has zero
  maintenance depth and large naive inclusion height.
- `Flat_n` (`n` sites with guard-free repair events): all `2^n-1` nonempty
  subsets are SM; `ESD = LAD = 0`; naive nested-SM height is `n-1`.
- A single guard-free base plus a chain of `k` dependent sites (`Tight_k`,
  `n=k+1`) realizes `ESD=k=n-1`, so the finite bound in Theorem 3.1(3) is
  tight when guard-free repair is allowed; `C_k` has `n=k+2` and `ESD=k` (one
  extra core site avoids a guard-free, self-starting event).

---

## 4. Counterexamples to naive depth notions

### 4.1 Serial counter: repair length is not depth `[counterexample]`

One site with values `0,...,k`; events `inc_j` enabled at value `j` and
writing `j+1` (`0 <= j < k`); damage resets `k` to `0`. From `0` to `k`
requires exactly `k` events, and every event reads/writes only the single
site. The site set is `SM` (a unique repair word exists), but there is no
distinct site `u` to ablate: `Nec = ∅` and `ESD = LAD = 0`. Counts: 1 site, `k`
events, `k+1` states, repair length `k`. This separates serial repair length,
event count, and local state resolution from organizational depth; it also
separates both from Bennett's logical depth (a single counter has a simple
description and long serial repair, while `C_k` has depth `k`, a short
description, and one-event single-damage repair). `[finite exact]` verified
for `k=1..6`.

### 4.2 Bundling independent cores inflates LAD while ESD stays 1 `[counterexample]`

Let `B_m` consist of `m` disjoint mutual two-site cores `K_1,...,K_m` and
attachment sites `a_1,...,a_{m-1}`, where `r_{a_j}` has guard equal to one
chosen site of `K_j` and writes `a_j`; damages at every site. Every core is
autonomous; each `a_j` depends on `K_j`. Then `ESD(B_m)=1` for `m>=2` (the
only cross-SCC edges are `K_j -> a_j`). Nevertheless the layers
`L_0 = K_1` and `L_j = {a_j} ∪ K_{j+1}` (`j=1,...,m-1`) form a valid layered
maintenance structure: each union `U_j` is SM (all attachments have their core
in the union; each core is autonomous); for `j=0`,
`U_1 \ L_0 = {a_1} ∪ K_2` is not SM because `a_1` needs `K_1`; for `j>=1`,
`U_{j+1} \ L_j = U_{j-1} ∪ L_{j+1}` is not SM because `a_{j+1}` needs
`K_{j+1}`, which was removed with `L_j`. So `LAD(B_m) >= m-1` while
`ESD(B_m)=1`. The script checks the layer conditions for `m=2..6` and exact
`LAD` by exhaustive search for `m=2,3` (`LAD=1,2`); for `m>=2`, `LAD` is
unbounded while `ESD` is constant. This is the exact formal version of the
bundling hazard for "nested self-maintaining sets with per-layer ablation":
a layer can stow an independent autonomous module next to a dependent site,
so the ablation chain is not a single causal support chain. Adding
indecomposability/connectedness side conditions to LAD is possible but is not
claimed here as sufficient; D3 recommends `ESD` (or a set-level refinement)
and records LAD as an unsound depth measure without such side conditions.

### 4.3 Other boundary cases

- **Naive nested-SM inclusion height fails on `F_k` and `I_m`** (Lemmas 2.3 and
  §3.3): `C_k` and `F_k` have the *same* naive height `k`, while their
  operational depths are `k` and `1`; `I_m` has naive height `m-1` and depth
  0. Therefore inclusion height of SM/organization sets (cf. COT/RAF posets) is
  not operational maintenance depth.
- **Static/no-repair controls:** a world with no damages satisfies `SM`
  vacuously under Definition 1.1; all such worlds are excluded from depth
  claims (the definitions require declared damages). The flat and independent
  worlds show zero depth despite active self-repair; no "activity selects
  depth" claim is made.
- **External repair collapse** (§2.2): adding a guard-free repair event for
  every site collapses `ESD` to 0. Necessity is relative to the declared
  event/damage alphabet, not to labels or material identity.
- **Relabeling:** depth and SM counts are invariant under site permutation;
  the script verifies `C_4` and `F_4` under a non-identity permutation (`ESD`
  and SM count preserved). This is relabeling invariance only, not
  representation invariance under coarse-graining or interface change (the
  serial counter and external-repair collapse are interface-change witnesses).
- **Success-predicate leak check:** depth is computed from event guards,
  damages, and reachability in the declared world; no predicate names
  "depth `k`" or candidate layers. The site names in the construction are
  arbitrary labels (relabeling check), and the bundling counterexample shows
  that a merely set-inclusion predicate would be fooled. This addresses D4's
  predicate-leak and incidental-correlation concerns at the level of D3's
  invariant; a full predicate/observation-interface separation is D4's scope.
- **Lane-D control mapping.** `vital_cut_or_structure_ablation` is addressed by
  `Nec`/`ESD` and the `LAD` necessity checks; `incidental_correlation_control`
  by the matched-count `C_k`/`F_k` separation and the `B_m` bundling control;
  `success_predicate_leak_check` by the operational definitions, relabeling
  check, and the explicit statement that no layer/depth symbol occurs in any
  success predicate. These are control mappings for this note's invariant, not
  claims of a complete lane-D protocol.

---

## 5. Infinite limit and nonuniformity

Let `C_∞` have sites `{c_0,c_1} ∪ {s_i : i >= 1}` (countably infinite),
events `r_{c0}`, `r_{c1}`, and `r_{si}` with guard `{s_{i-1}}` (`s_0 := c_0`)
for all `i >= 1`, and single-site damages at every site. Declare the
organization profile to be "all sites active" and restrict allowed damages to
finite sets `F ⊂ V∞` (any finite set of sites is set to 0).

- For every finite damage set `F` that does not contain both `c_0` and `c_1`,
the organization is finitely repairable: repair a damaged core site from its
partner if needed, then repair `s_1,...,s_m` in increasing order up to the
largest damaged index; each step reads an active predecessor. Thus every such
finite damage is repairable (in particular every single-site damage).
- There is no uniform finite repair budget over finite damages: damaging
  `{s_1,...,s_m}` (core intact) requires exactly `m` events in order, since
  `r_{s_i}` is the unique writer of `s_i` and its guard `s_{i-1}` must be
  restored first; hence the minimum repair length is `m` and diverges.
- From the all-zero state (all infinitely many sites 0) no event is enabled;
  no finite word reaches any active state. From a state with infinitely many
  inactive `s_i`, no finite word can activate all of them. The finite damage set
  `{c_0,c_1}` is also unrecoverable (both core mutual guards fail), so closure
  here is damage-model-relative. Thus `C_∞` exhibits
  unbounded organizational depth and finite-damage self-maintenance without
  finite generation from zero; it is a limit of the `C_k` family, not a
  spontaneous-origin construction. `[boundary]` / `[open]` whether a
  homogeneous rootless organization can realize unbounded depth without a
  supplied core; this connects to D4 F8 and to Round-1 open questions.

---

## 6. Relation to prior work and round-1 lineage

External literature was read at primary-source level for definitions; no prior
occurrence of this exact operational ESD theorem was located, and no novelty
or priority claim is made (the graph-theoretic height is standard; the
contribution here is the operational maintenance/ablation interpretation and
the matched-count separations).

- **Chemical Organization Theory (COT).** Dittrich & Speroni di Fenizio (2007,
  "Chemical Organisation Theory", *Bull. Math. Biol.* 69(4):1199–1231, DOI
  `10.1007/s11538-006-9130-8`; 2005 preprint, arXiv:q-bio/0501016,
  `https://arxiv.org/abs/q-bio/0501016`) define (2005 preprint Defs. 2–7,
  pp. 1–2) closed sets (Def. 2), closure (Def. 3), semi-self-maintenance
  (Def. 4), semi-organizations (Def. 5), self-maintenance by a nonnegative flux
  vector (Def. 6), and an organization as a closed, self-maintaining set
  (Def. 7); in consistent reaction systems organizations form a lattice
  (Lemma 3, preprint p. 4). Their
  organizational hierarchy is set inclusion of organizations, not operational
  repair-support depth. `F_k` (Boolean lattice of `2^k` SM sets, `ESD=1`), `I_m`
  (all unions of cores SM, `ESD=0`), and `B_m` (LAD inflated while `ESD=1`) show
  that inclusion-lattice height does not determine maintenance depth; COT
  remains a neighboring static closure notion, not a substitute for Definition
  1.3.
- **RAF theory.** Hordijk & Steel (2018, "Autocatalytic Networks at the Basis
  of Life's Origin and Organization", *Life* 8(4):62, DOI `10.3390/life8040062`,
  `https://www.mdpi.com/2075-1729/8/4/62`) define RAF sets (RA + F-generated) in
  §4 and discuss the poset of subRAFs, irreducible RAFs (minimal elements),
  closed RAFs, and the many hierarchical levels of subRAFs in §5. As with COT,
  this is an inclusion poset of self-sustaining reaction sets; it does not by
  itself supply the single-damage ablation/necessity support relation used here.
  The warning is the same: nested self-maintaining sets can be numerous without
  a long essential-support chain (`I_m`, `F_k`).
- **SDAS hierarchies.** Peng, Linderoth & Baum (2022, "The hierarchical
  organization of autocatalytic reaction networks and its relevance to the
  origin of life", *PLoS Comput. Biol.* 18(9):e1010498, DOI
  `10.1371/journal.pcbi.1010498`) define seed-dependent autocatalytic systems
  and trophic tiers, and explicitly distinguish scaffolding: a lower-tier
  structure can be essential to activate a higher-tier structure while the
  higher tier is robust to removal of the scaffold once built (§2.1; definitions
  in Table 1). This is a primary-literature witness that activation/extension
  hierarchy and maintenance hierarchy are different; D3 therefore separates
  seeded activation depth (§2.1) from maintenance ESD and leaves extension
  necessity to D4's staging. `C_k` makes lower layers necessary for *repair* of
  the next site (damage-conditional maintenance necessity), not for immediate
  presence; without damage to the dependent, higher sites persist after a lower
  ablation.
- **Logical depth.** Bennett (1988, "Logical Depth and Physical Complexity",
  in *The Universal Turing Machine: A Half-Century Survey*, ed. R. Herken,
  Oxford University Press, pp. 227–257;
  `https://www.cs.ucdavis.edu/~doty/papers/LogicalDepthAndPhysicalComplexity.pdf`)
  defines logical depth via the time required by a universal Turing machine to
  generate an object from an algorithmically random input (Abstract), with an
  `s`-significant finite-string version in §3 (Definition 1; source PDF p. 16).
  Logical depth is a computational/algorithmic notion; it is not the operational
  maintenance support depth here (serial counter: long serial production,
  `ESD=0`; `C_k`: simple compressible world, `ESD=k`; one-event single-damage
  repair). No transfer between them is claimed.
- **Round-1 lineage.** Round 1 (`notes/spontaneous_organization/SYNTHESIS_ROUND1.md`)
  recorded that no lane operationally tested organization necessary for its own
  continuation (open question 12), flagged that Team-2's nested M-sets/repair
  depth `ρ` and Team-1's cumulative chains lacked an operational necessity
  measure, and warned (D1 caveat) that matched-budget minima were largely
  one-site-write artifacts. D3 directly addresses those gaps for maintenance
  depth: `C_k`/`F_k` share all the one-site-write counts, while depth differs;
  `B_m` shows nested-set nesting alone is insufficient; `ESD` is an operational
  ablation invariant rather than an inclusion or activity count. The supplied
  core is explicitly declared (not generated), preserving Round-1's
  supplied-vs-generated distinction.

---

## 7. Exact verification performed

Script: `experiments/spontaneous_organization/round2/d_organizational_necessity/depth_families.py`
(stdlib only; deterministic; writes no files; prints one canonical JSON
object).

Command:
```
python3 experiments/spontaneous_organization/round2/d_organizational_necessity/depth_families.py
```

Observed exact results (all assertions passed, exit code 0):

- `C_k` for `k=1..6`: `n=k+2`, `events=k+2`, `damages=k+2`, `states=2^{k+2}`,
  `SM subsets=k+1`, `ESD=k`, `LAD=k`, seeded assembly length `k` with `1` legal
  order, single-damage repair length `1`.
- `F_k` for `k=1..6`: identical counts, `SM subsets=2^k`, `ESD=1`, `LAD=1`,
  seeded assembly length `k` with `k!` legal orders, single-damage repair
  length `1`.
- Naive nested-SM height: `k` for both `C_k` and `F_k` (`k=1..6`).
- `I_m` for `m=1..4`: `ESD=LAD=0`, `SM subsets=2^m-1`, naive height `m-1`.
- `B_m`: `ESD=1`; valid constructed layers `m-1` for `m=2..6`; exhaustive
  `LAD=1,2` for `m=2,3`; script asserts layer conditions for all listed `m`.
- `T_k` for `k=0..4`: `n=2^{k+1}-1` (`1,3,7,15,31`), `ESD=k`.
- Serial counter `k=1..6`: 1 site, `k` events, `k+1` states, repair length `k`,
  `ESD=LAD=0`.
- `Flat_n` for `n=2..7`: `SM subsets=2^n-1`, `ESD=LAD=0`, naive height `n-1`.
- OR-guard world: operational `ESD=1`, `Nec` = `∅,{c},∅,{b}`, union-guard graph
  height `3`.
- Padding `C_3,C_4` with `pad=1,3`: `ESD` unchanged at `3,4`.
- External guard-free repair for every site of `C_k` (`k=1..4`): `ESD=0`.
- Exhaustive single-guard MGR worlds: `n=3` (64 worlds) and `n=4` (4096
  worlds), `SM` mismatches `0`, `ESD` mismatches `0` over all subsets.
- Relabeling `C_4`,`F_4` under a non-identity permutation: `ESD` and SM counts
  preserved.
- Tight bound worlds (`n=k+1`, `ESD=k`) for `k=1..6`.

Deterministic output SHA-256 (two runs identical):
`0b6b868daface4e28d83a2a8f00f424fd766568f6cc82ef2420467f97f633d83`.
The script is the exact finite check; the class-level statements in §§2–3 are
proved in the text for all `k` and all MGR worlds, not extrapolated from the
finite runs.

---

## 8. Scope, residual risks, and open directions

- **Model scope.** Deterministic, finite, binary, one-site-write, monotone
  guarded repair, single-site damage, organization profile = all designated
  sites active. No probability, fairness, typicality, scheduler, spatial
  geometry, metric, clock, or physical substrate. `SM` is existential
  per-damage repair (not a common-policy or fair-repair claim). The supplied
  core is an initial condition; no spontaneous formation, extension from raw,
  or evolutionary selection is claimed. `ESD` is one structural depth
  invariant, not a scalar proxy for organization, persistence, or generativity;
  higher depth is not claimed better, more persistent, or more generative. The
  exact profile table (SM subset count, ESD, LAD, assembly length/orders,
  single-damage repair length) is reported rather than any single scalar.
- **Freshness/representation.** `ESD` is relative to the declared site/event/
  damage interface. It is not invariant under coarse-graining, role merging,
  or adding/removing repair events (external-repair collapse; serial counter);
  it is invariant under relabeling. Roles not tied to sites (tokens,
  observables, coarse partitions) are open. The infinite limit `C_∞` is a
  declared infinite-site model with finite damage sets; finite-state results
  are not silently transferred to infinite claims.
- **Naive definitions delimited.** Nested SM inclusion height (wrong on
  `F_k`/`I_m`), layered ablation depth without indecomposability (inflated by
  `B_m`), union-of-guards graph height under OR-guards (wrong on the 4-site
  OR world), repair-word length/state iteration (wrong on the serial counter),
  and site/event/state counts (identical for `C_k`/`F_k`) are all recorded as
  boundaries, not silently ignored.
- **Open.** (i) Set-level/hypergraph (AND-OR) essential depth for OR guards;
  (ii) stochastic/fair/typical maintenance depth and its relation to
  quasi-stationary survival (Programs A/F); (iii) depth under generated/
  adaptive connectivity and matched resource costs (Program B); (iv) whether
  unbounded depth is achievable in a homogeneous rootless world without a
  supplied core (Programs A/C/H); (v) relation to D4 extension depth and
  Round-1 cumulative capability; (vi) representation-invariant/coarse-grained
  depth; (vii) whether maintenance depth predicts persistence or generativity
  in any non-tautological sense. No Lean formalization is claimed here;
  Theorem 3.1 and the `C_k`/`F_k` formulas are finite combinatorial proofs
  ready for later formalization if selected as load-bearing.
