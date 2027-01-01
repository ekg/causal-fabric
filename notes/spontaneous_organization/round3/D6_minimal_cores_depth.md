# D6 — Minimal self-maintaining cores: maintenance depth, self-enabling depth, and repair closure

*Round 3, Program D, D6 note. Additive only; the files written for this task
are this note and the `experiments/spontaneous_organization/round3/d_necessity/`
tree. Mandatory reads completed in full before analysis: `AGENTS.md`,
`DIRECTION.md`, `AUTONOMOUS_ORGANIZATION_AGENDA.md`,
`manuscript_necessary_fabric.md`,
`notes/spontaneous_organization/round2/orientation.md`,
`notes/spontaneous_organization/round2/OPERATOR_DIRECTIVE.md`,
`notes/spontaneous_organization/round2/D2_minimal_self_maintaining.md`,
`notes/spontaneous_organization/round2/D3_infinite_organizational_depth.md`,
and `notes/spontaneous_organization/round3/orientation.md`. Governing vision:
`DIRECTION.md`. No global clock, metric, spatial lattice, scheduler,
probability law, physical/quantum/gravity/agency/selection claim, or novelty
claim is made.*

**Status vocabulary.** `[theorem]` = proved for the declared model class;
`[finite exact]` = exact exhaustive enumeration/BFS of a declared finite
class; `[counterexample]` = exact finite witness delimiting a definition or
claim; `[boundary]` = scope/interface limitation; `[open]` = unresolved.
Counts of worlds, tests and probes are verification scaffolding, not conceptual
progress.

## Report (≤200 words)

Round 3 D6 separates three notions in finite clockless one-site-write worlds:
repair closure `RC(A)` (one-shot single-site restoration inside `A`),
maintenance depth `MD(A)` (SCC-condensation height of operational
repair-necessity among sites, defined only when `RC` holds), and self-enabling
depth `SED(A;x0)` (SCC-condensation height of origin-relative generation
necessity). I prove that in one-event-per-site binary monotone guarded-repair worlds,
`RC(A)` iff `A` is predecessor-closed; minimal nonempty `RC` cores are exactly
source SCCs, so guarded cores have size at least two, all sizes `2..n` occur,
and guarded `MD≤n−2` (tight). Exhaustive search over all 4,164 worlds
(`n=2,3,4`; 61,900 subset checks) confirms this and that `MD` equals
guard-condensation height. A ternary two-mode family with identical
site/event/damage/state counts, complete `RC`, repair cost one and generation
length `k` realizes all four `(MD,SED)` pairs `(k,k),(1,1),(1,k),(k,1)`, plus
`RC=false` with `SED=k`; exact exhaustive search over 84 2×2 and 258 2×3 worlds
and `k≤8` corners confirms formulas. Minimal-core size does not bound depth
(`r`-cycles), and `SED` collapses to zero when the origin supplies the
organization. All results finite exact; no physical lift claimed.

---

## 0. Orientation record (AGENTS.md requirement)

1. **Conceptual question from `DIRECTION.md`.** What organization is
   *necessary* for its own continuation, and how can the number of
   operationally required support layers grow without bound without being
   confounded with site/event counts, repair-word length, or mere inclusion
   height? The Round-2 D3 work introduced an essential-support depth for
   repair-closed binary worlds, while D2 separated static closure, one-shot
   repair, robust `D`-closure, regeneration and self-enabling guards. D6 asks
   which of those notions is actually a *depth*, which is a *closure
   predicate*, and which is an *origin-relative enabling* property, and seeks
   minimal self-maintaining organizations and infinite depth families with
   exact minimality/counterexample certificates.
2. **Alternative explanations and assumptions.** Apparent depth may be (i)
   site/event/state count; (ii) shortest assembly or repair-word length;
   (iii) nested inclusion height of acceptance sets; (iv) minimal-core size;
   (v) the accidental choice of a supplied origin or a supplied seed core;
   (vi) a single scalar combining activity and repair; or (vii) an artifact of
   the damage interface (raw reset versus a distinct damaged value). Declared
   assumptions: finite deterministic local-event worlds with one-site writes;
   binary monotone guarded-repair (MGR) worlds for minimal cores; a ternary
   two-mode family with alphabet `{0,1,2}`, active value `1`, raw `0`, damaged
   `2`; events are partial local rules; histories are finite event words and
   length is event cost, not physical time. No scheduler, probability, metric,
   lattice or external geometry is assumed. `RC` is one-shot single-site
   repair in the induced world `W|_A` (D3's `SM`), not robust `D`-closure.
3. **Advance, boundary result, failure.** Advance: an exact separation of three
   operationally distinct notions on the same worlds; an exact class theorem
   identifying minimal `RC` cores with source SCCs and sharp guarded depth
   bound `n−2`; a factorial family with identical counts realizing every
   `(MD,SED)` combination; exact origin-relativity and non-self-maintaining
   enabling-source counterexamples; and exact exhaustive finite searches.
   Boundary results: in binary raw-reset single-input-guard MGR with a source-SCC
   seed, `SED` equals `MD` on all checked worlds, so the separation is
   interface-relative; in multi-guard MGR, seeding all source repair SCCs can
   fail to generate downstream AND-cycles (9/64 at `n=3`, 1080/4096 at `n=4`);
   nested cycles of minimal cores have `MD=0`; `SED=0` whenever the origin
   already contains the organization. Failure would be calling any one of
   these a scalar measure of organization, claiming supplied seeds are
   spontaneous origins, or conflating one-shot `RC` with `D`-closure.
4. **Avoiding count/checklist progress.** The exhaustive counts (4,164 MGR
   worlds, 84+258 mode worlds, `k≤8` families), 13 pytest assertions, 26
   tamper probes and digest are verification scaffolding. The load-bearing
   contribution is the three-way operational separation, the source-SCC
   minimality theorem, and the exact counterexamples showing where natural
   depth definitions and interface choices fail.
5. **Unresolved and possible redirection.** Open: robust/adaptive repair
   closure (`D`-closure, stochastic/fair repair) as a depth base; set-level
   (OR/AND hypergraph) maintenance depth when sites have alternative repair
   pathways; representation-invariant/coarse-grained depth; depth under
   generated/adaptive connectivity and matched resource costs; whether
   unbounded depth is achievable in a homogeneous rootless world without a
   supplied core; and whether any causal depth predicts persistence or
   generativity non-tautologically. Findings redirect beyond D3's single
   binary-depth invariant toward interface-indexed profiles `(RC, MD, SED)`,
   and away from treating "minimal core" as one canonical object.

---

## 1. Operational definitions

### 1.1 Finite local-event world

A finite one-site-write world is `W = (V, Q, E, δ, x0)` with finite site set
`V`, finite alphabet `Q={0,…,b−1}`, value `1` the unique role-active value,
raw value `0`, a declared damage value `δ∈{0,2}`, a finite event family `E`,
and an origin state `x0`. Each event `e=(R_e,w_e,r_e)` has footprint
`R_e⊆V` containing its single write site `w_e` and a partial deterministic
local rule `r_e : ∏_{u∈R_e} Q ⇀ Q`. A history is a finite legal event word.
For `A⊆V`, the induced world `W|_A` retains events with `w_e∈A` and
`R_e⊆A`; `Collect(A)` is the state with value `1` exactly on `A` and raw `0`
outside. A single-site damage `d_v` maps a state with `x_v=1` to `0` (MGR
class) or to `2` (ternary D6 family). No global clock, adjacency, metric,
lattice or scheduler is assumed.

### 1.2 Repair closure, maintenance depth, self-enabling depth

Fix a nonempty organization profile `A⊆V`.

* **Repair closure `RC(A)`** (one-shot single-site closure): for every `v∈A`,
  the state `d_v(Collect(A))` can reach `Collect(A)` by a finite legal word in
  `W|_A`; intermediate states are unrestricted. It is a Boolean predicate,
  not a depth. (D2's `one_shot_repair` uses the full event family; D3's `SM`
  uses the induced-world restriction, which is what D6 uses. D2's robust
  `DClosure` quantifies over the entire repair attractor and is strictly
  stronger; D2 proves no nonempty `Attr(K)` is `D`-closed in finite guarded
  worlds with single-site raw resets.)
* **Maintenance necessity and depth `MD(A)`**: defined when `RC(A)` holds.
  For `v∈A`, let
  `MNec_A(v) = {u∈A\{v} : d_v(Collect(A)) cannot reach Collect(A) in W|_A
  after deleting every event whose footprint contains u}`.
  Let `H_A` have edge `u→v` when `u∈MNec_A(v)`. `MD(A)` is the longest
  directed path (in edges) in the SCC condensation of `H_A`; a single SCC with
  no inter-SCC edges has `MD=0`. Mutual repair cycles collapse to one level,
  so `MD` counts strictly ascending repair-support layers.
* **Self-enabling necessity and depth `SED(A;x0)`**: defined when
  `Collect(A)` is reachable from `x0` restricted to `A` in `W|_A`. For
  `v∈A`, let
  `SNec_A(v;x0) = {u∈A\{v} : v is active in some state reachable from x0 in
  W|_A, but no state with v active is reachable from x0 in W|_{A\{u}}}`.
  Let `G_A(x0)` have edge `u→v` when `u∈SNec_A(v;x0)`; `SED(A;x0)` is the
  longest directed path (in edges) in its SCC condensation (`0` if no
  inter-SCC edges). An edge `u→v` is a nested self-enabling gateway: with
  `u` ablated, the capability/role `v` is not generable from the declared
  origin. This refines D2's single `Gateway(K→g)` predicate into a graph
  height. `SED` is origin-relative by definition; it is not a property of an
  organization alone.
* A **minimal self-maintaining core** for `RC` is an inclusion-minimal
  nonempty `A⊆V` with `RC(A)`.

**Terminology correction relative to D2/D3.** D3 called its per-damage
condition `SM(A)` and used it both as the repair closure prerequisite and as
the base for `ESD(A)`. In D6, `SM`/`RC` is explicitly the Boolean repair
closure, `ESD` is the maintenance depth `MD`, and `SED` is a new, logically
independent generation/enabling depth. The three must not be collapsed.

---

## 2. Exact theorems

### 2.1 Binary MGR minimal cores and maintenance depth

Let a **one-event-per-site binary MGR world** have `V={0,…,n−1}`, alphabet `{0,1}`,
damage value `0`, and exactly one event `r_v` per site with guard
`P(v)⊆V\{v}`: `r_v` is enabled iff `x_v=0` and `x_u=1` for all
`u∈P(v)`, and writes `x_v:=1`. A world is **guarded** when `P(v)≠∅` for all
`v`. This is D3's MGR class with one event per site (D3 allowed arbitrary
sets `P(v)`).

**Theorem 1 `[theorem]`.** For every nonempty `A⊆V`:

1. `RC(A)` holds iff `A` is predecessor-closed: `P(v)⊆A` for all `v∈A`.
2. The inclusion-minimal nonempty `RC` sets are exactly the **source SCCs**
   of the guard digraph `G=(V,{u→v : u∈P(v)})`. In a guarded world every
   minimal core has size at least `2`; every size `2..n` is attained; the
   minimal cores are pairwise disjoint and need not be unique.
3. If `RC(A)`, then `MNec_A(v)=P(v)` and `MD(A)` equals the longest path
   (in edges) in the SCC condensation of the induced guard digraph `G[A]`.
   In a guarded `n`-site world `MD(A)≤n−2` for every `RC(A)`, and this is
   tight.

*Proof.* (1) If `A` is predecessor-closed, damage `d_v` from `Collect(A)`
leaves every `u∈P(v)⊆A` active, so `r_v` restores `v` in one event. If
`u∈P(v)\A`, then `r_v` is the unique writer of `v` and requires `u`; no word
in `W|_A` can write `v`, so `d_v` is unrepairable. (2) A source SCC `S` has no
incoming edge from `V\S`, so it is predecessor-closed. If nonempty `B⊊S` were
closed in `W`, strong connectivity of `S` would give an edge entering `B`
from `S\B`, contradiction; hence `S` is minimal. Conversely, if `A` is
minimal closed, the induced digraph `G[A]` has a source SCC `S`; closedness of
`A` ensures `S` has no incoming edge from `V\S` either, so `S` is a closed
subset of `A`, and minimality gives `S=A`. Guardedness rules out a singleton
source SCC because `P(v)` cannot contain `v`: a singleton closed `{v}` would
require `P(v)=∅`. A directed `r`-cycle on `r` sites is strongly connected
with no external incoming guard, giving a minimal core of size `r`; for
`r<n` add any guards from the cycle to the remaining sites. Distinct source
SCCs are disjoint by definition. (3) With all of `A\{v}` active, the unique
writer `r_v` repairs `v`; if `u∈P(v)`, deleting events touching `u` leaves
`r_v` unable to fire; if `u∉P(v)`, `r_v` itself avoids `u`. Thus
`MNec_A(v)=P(v)` and `H_A=G[A]`. A condensation path of `h` edges visits
`h+1` SCCs; in a guarded world the first has at least `2` sites and each
remaining at least `1`, so `2+h≤|A|≤n`, i.e. `h≤n−2`. D3's catalyst chain
`C_k` (two-site mutual core plus `k` dependent sites; `n=k+2`) has guard
condensation height `k` and attains the bound. ∎

**Exact finite confirmation `[finite exact]`.** All one-event-per-site MGR worlds
for `n=2,3,4` were exhaustively enumerated: `4`, `64`, and `4,096` worlds
(`61,900` nonempty subset checks). `RC=predecessor-closed` mismatches: `0`;
minimal-core = source-SCC mismatches: `0`; full-profile `MD` = guard
condensation-height mismatches: `0`; guarded singleton `RC` violations: `0`;
guarded maximum `MD`: `0,1,2` (`=n−2`); guarded worlds attaining the bound:
`1,9,144`. Guarded minimal-core size totals: `n=2`: size2 `{2:1}`; `n=3`:
`{2:9,3:18}`; `n=4`: `{2:294,3:504,4:1606}` (sum exceeds world count by
multi-core worlds: `3` guarded `n=4` worlds have two disjoint minimal cores).
Unguarded singleton positive controls exist as expected (`3,37,1695` worlds).
Source-SCC-seeded generation (`SED` vs `MD`) is examined in Proposition 3.3
(§2.3) and §4 item 6.

### 2.2 The two-mode ternary family: independent `MD` and `SED`

For `k≥0`, define `Mode(k; gen, rep)` as follows. Sites are
`a=0`, `b=1`, and `v_1=2,…,v_k=k+1`. Alphabet is `{0,1,2}`, active value `1`,
origin `x0=(1,1,0,…,0)` (core supplied active), and single-site damage maps
`1→2`. Events:

* core repairs `repair_a`: `(a=2,b=1)→a:=1`; `repair_b`:
  `(b=2,a=1)→b:=1`;
* for each `i=1..k`, a generation event `gen_i` writes `v_i: 0→1`, guarded by
  `v_{i-1}=1` in **chain** mode (with `v_0:=a`) or by `a=1` in **flat** mode;
* a repair event `rep_i` writes `v_i: 2→1`, guarded by the same predecessor
  in **chain** mode, by `a=1` in **flat** mode, or absent in **none** mode.

All modes are per-site choices. Thus `gen ∈{chain,flat}^k`,
`rep∈{chain,flat,none}^k`, giving `4^k` full-repair worlds and `6^k`
three-mode worlds. Write `CC` (chain/chain), `FF` (flat/flat), `CF`
(chain-gen/flat-repair) and `FC` (flat-gen/chain-repair) for the four corners
with pure modes.

**Theorem 2 `[theorem]`.** For every `k≥0` and every mode assignment:

1. The all-`A` profile is reachable from `x0`; a shortest generation word has
   length `k`, with `1` shortest word if all generation modes are `chain` and
   `k!` if all generation modes are `flat`.
2. The full profile `A=V` satisfies `RC` iff no extension site has repair mode
   `none`. When `RC` holds, every single-site damage is repaired in exactly one
   event. The unique inclusion-minimal `RC` core is `{a,b}` (size `2`), even
   when the full profile fails `RC`.
3. If `RC(V)` holds, then for `k=0`, `MD=0`; for `k≥1`,
   `MD(V) = 1 + (longest run of consecutive chain repair modes among
   positions 2,…,k)`. If some repair mode is `none`, `MD(V)` is undefined.
4. For every mode assignment, `SED(V;x0)=0` for `k=0` and, for `k≥1`,
   `SED(V;x0) = 1 + (longest run of consecutive chain generation modes among
   positions 2,…,k)`. In particular `SED` is independent of all repair modes,
   including `none`.

*Proof.* (1) If `gen_i` is chain, generate in order `v_1,…,v_k` (each reads an
active predecessor); if flat, each `v_i` reads `a` and all orders are legal,
giving `k!` permutations of the shortest length `k` (one event is needed to
write each of the `k` inactive sites, so length `k` is minimal). (2) Core
sites are repaired by the mutual core events. For an extension site `v_i`, a
single damage sets `v_i=2` and leaves all other sites active; `rep_i`, if
present, uses an active guard and restores `v_i` in one event. If `rep_i` is
absent, no event writes `v_i` from `2` to `1` (generation events only write
from `0`), so damage to `v_i` is unreparable; hence full `RC` fails. Any `RC`
set must contain `a` and `b`: without `b`, damage to `a` cannot be repaired
(the only `a`-writing event reads `b=1`), and without `a`, damage to `b`
cannot be repaired; `{a,b}` itself is `RC`, so it is the unique minimal core.
(3) For `MD`, `MNec_A(a)={b}` and `MNec_A(b)={a}`; for `v_1`, `rep_1` reads
`a` in both chain and flat modes, so `MNec_A(v_1)={a}`; for `i≥2`, chain
`rep_i` reads `v_{i-1}` so `MNec_A(v_i)={v_{i-1}}`, while flat `rep_i` reads
`a` so `MNec_A(v_i)={a}`. The core is one SCC; a chain edge advances one
level, a flat edge resets the extension to level 1, giving the stated longest
run. (4) For `SED`, `SNec_A(a)=SNec_A(b)=∅` because both are active at `x0`
(removing the other site leaves the site itself active at the origin). For
`v_1`, `a` is necessary in both generation modes (`SNec(v_1)={a}`). For
`i≥2`, a flat `gen_i` reads `a` and requires no other extension site, while
a chain `gen_i` requires `v_{i-1}`: removing `v_{i-1}` blocks `v_i`; and
removing `a` blocks every extension site because all generation chains
ultimately start at `a`. Thus `a` gates every extension site, and chain runs
add consecutive predecessor necessities; longest-path height is `1 + longest
chain run` with the same reset at flat modes. Repair modes do not occur in
generation reachability. ∎

**Corollary 2.1 (four corners, matched counts).** For every `k≥2`, the four
pure-corner worlds `CC_k, FF_k, CF_k, FC_k` have identical site count `k+2`,
event count `2+2k`, damage count `k+2`, state-space cardinality `3^{k+2}`,
complete `RC`, single-damage repair length `1`, and shortest generation length
`k`, while:

| family | generation | repair | `MD` | `SED` | shortest generation orders |
|---|---|---|---|---:|---:|---:|
| `CC_k` | chain | chain | `k` | `k` | `1` |
| `FF_k` | flat | flat | `1` | `1` | `k!` |
| `CF_k` | chain | flat | `1` | `k` | `1` |
| `FC_k` | flat | chain | `k` | `1` | `k!` |

Thus `(MD,SED)` takes all four pairs `(k,k),(1,1),(1,k),(k,1)` under matched
counts and matched repair cost. The order count `1` vs `k!` is not itself a
depth: `CC` and `CF` share order count `1` but differ in `MD`; `FC` and `FF`
share `k!` but differ in `MD`.

**Exact finite confirmation `[finite exact]`.** The `2×2` family was
exhaustively enumerated for `k=1,2,3`: `4+16+64=84` worlds, `0` full-`RC`
failures, `0` formula mismatches for `MD`/`SED`, `0` minimal-core mismatches,
and all four `(MD,SED)` combinations occur at `k=2` with exactly `4` worlds
each (`k=3`: all nine pairs from `(1,1)` to `(3,3)`, counts `4,8,4,8,16,8,4,8,4`).
The `2×3` family was exhaustively enumerated for `k=1,2,3`:
`6+36+216=258` worlds; `RC=true` counts `4,16,64` and `RC=false` counts
`2,20,152`, exactly matching “no repair mode is `none`”; `0` mismatches for
`MD`, `SED`, and unique minimal core `{a,b}`; `SED` values `1..k` occur
regardless of repair modes. Pure-corner families were checked for `k=0..8`
(`k=0` core-only: `RC=true, MD=0, SED=0`, unique core `{a,b}`); all counts
and formulas in Corollary 2.1 hold.

### 2.3 Repair closure is not depth; origin and seed boundaries

**Proposition 3.1 `[theorem/counterexample]` (three-way independence).**
(i) `RC` is a Boolean predicate independent of both depths: in the `2×2`
family all worlds have `RC=true`, `MD∈{1..k}`, `SED∈{1..k}`; in the `2×3`
family `RC=false` occurs while `SED∈{1..k}` and `MD` is undefined; the
core-only world has `RC=true, MD=0, SED=0`.
(ii) `SED` can be positive while the organization is not self-maintaining:
in `Mode(k; chain^k, none^k)` the full profile has `RC=false`, `MD`
undefined and `SED=k`; moreover the subset `A={a}∪{v_1,…,v_k}` (core site
`b` omitted) is `RC=false` yet `SED(A;x0)=k` for chain generation (and `1` for
flat generation), so a non-self-maintaining enabling source of size `k+1` can
have unbounded enabling depth.
(iii) `SED` is origin-relative while `MD` is not: for any two-mode world with
`x0'=Collect(V)`, `SNec=∅` and `SED(V;x0')=0`, while `MD(V)` is unchanged
(`k` for `CC/FC`, `1` for `FF/CF`). Thus supplying the organization in the
origin collapses enabling depth without changing maintenance depth.

*Proof.* Immediate from Theorem 2 and the definitions; see exact rows in
`data/d6_results.json` (`seed_a_only_rc=false`, `seed_a_only_sed=k` for
`CC/CF`, `1` for `FF/FC`; `sed_with_all_active_origin=0` for all four corners;
`no_repair_rows` `RC=false, MD=null, SED=k`). ∎

**Proposition 3.2 `[finite exact]` (minimal-core size does not determine
depth).** For each `r=2..8`, the directed `r`-cycle `Cyc_r` (binary MGR,
`P(v)={v−1 mod r}`, single-site damage to `0`) has exactly one nonempty `RC`
subset, namely the whole `r`-cycle; it is therefore the unique minimal core
of size `r`, and `MD(Cyc_r)=0` because the repair-necessity graph is a single
SCC. Conversely `CC_k` has a unique minimal core of fixed size `2` and
`MD=SED=k`. Hence neither minimal-core size nor minimal-core count bounds
organizational depth. Exact rows: `r=2..8`, `minimal_core_count=1`,
`minimal_core_size=r`, `rc_subset_count=1`, `md_full=0`; corners
`minimal_rc_cores_sites=[[0,1]]` for all `k≤6` checked. ∎

**Proposition 3.3 `[finite exact/boundary]` (damage-interface and guard
boundary).** (i) In the binary MGR class with raw reset `1→0`, generation and
repair use the same events. For all single-input-guard worlds (each `|P(v)|=1`) at
`n=2,3,4` (`1+8+81=90` worlds), seeding every source SCC active makes the full
profile generatable, and `SED(V;seed)=MD(V)` (`0` mismatches). This is a
boundary: the `MD`/`SED` separation of §2.2 relies on the declared damaged
value `2` distinguishing damaged from raw, or on distinct generation/repair
rules. (ii) In arbitrary multi-guard MGR worlds, seeding all source repair
SCCs is not sufficient for generation: at `n=3`, `9/64` worlds (and `n=4`,
`1080/4096`) have an unseeded downstream AND-cycle; e.g. `P(0)={1,2}`,
`P(1)={0}`, `P(2)=∅` seeds `{2}` but cannot activate `{0,1}` because site 0
needs both `1` and `2`. Whenever generation succeeds in the exhaustive
`n≤4` worlds, `SED=MD` (`0` mismatches among the 4, 55 and 3016
generatable worlds). Repair-closed source SCCs therefore need not self-enable all repair
closure; generation requires a seed per dependent AND-cycle. ∎

---

## 3. Exact finite searches performed

All results are in `data/d6_results.json`; commands in §6. Every mismatch
field below is `0` unless stated.

| Search | Scope | Exact outcome |
|---|---|---|
| MGR exhaustive | all `4, 64, 4096` one-event-per-site worlds `n=2,3,4`; `61,900` subset checks | `RC` iff predecessor-closed; minimal cores = source SCCs; singleton guarded violations `0`; full `MD` = guard height; guarded max `MD = 0,1,2 = n−2`; core sizes `2..n` attained; `3` guarded `n=4` worlds with two disjoint minimal cores |
| MGR source-seeded | all `4,164` worlds | generatable `4, 55, 3016`; not generatable `0, 9, 1080`; `SED=MD` among generatable `0` mismatches; single-input-guard `n=2,3,4` counts `1,8,81`, `0` not-generatable, `0` `SED=MD` mismatches |
| `2×2` factorial | all `4+16+64=84` worlds `k=1,2,3` | full `RC` failures `0`; `MD`/`SED` formula mismatches `0`; unique minimal core `{a,b}` mismatches `0`; `k=2` all four `(MD,SED)` pairs occur `4` times each |
| `2×3` factorial | all `6+36+216=258` worlds `k=1,2,3` | `RC=true` iff no `none` repair; mismatches `0`; `SED` independent of repair mode; `SED` values `1..k` observed |
| corners/infinite | `CC,FF,CF,FC` for `k=1..8` plus core `k=0` | matched counts; profiles `(k,k),(1,1),(1,k),(k,1)`; shortest generation length `k`; repair length `1`; all-active-origin `SED=0`; seed-`a` `RC=false`, `SED=k`/`1` |
| no-repair family | `k=1..8` | full `RC=false`, `MD=null`, `SED=k`, minimal core `{a,b}` |
| directed cycles | `r=2..8` | unique minimal core = whole cycle of size `r`; `rc_subset_count=1`; `MD=0`; not generatable from all-raw |
| D3 consistency | `k=1..6` binary chain/fork | chain `MD=k`, fork `MD=1`; `RC` subset counts `k+1 / 2^k`; minimal core `{0,1}` |

---

## 4. Counterexamples, boundaries, and naive depth failures

All witnesses are in `data/d6_results.json` with exact finite checks.

1. **Counts do not determine depth.** `CC_k,FF_k,CF_k,FC_k` share site, event,
   damage, state-space counts, full `RC`, single-damage repair length `1`, and
   shortest generation length `k`, but realize `(MD,SED) = (k,k),(1,1),(1,k),
   (k,1)` (`k=2` seeds all four; `k=2..8` checked). No scalar function of
   those counts determines either depth.
2. **Repair closure does not imply depth.** All `2×2` worlds are `RC` with
   one-event repair, yet their `MD` and `SED` range over `1..k`; the core pair
   has `RC=true, MD=0, SED=0`. Conversely `no_repair` worlds have `SED=k` with
   `RC=false`; repair closure is neither necessary nor sufficient for positive
   enabling depth.
3. **Origin relativity.** Supplying the full organization in `x0` makes
   `SED=0` while `MD=k` (`sed_with_all_active_origin=0`). A supplied core, a
   supplied scaffold, and a spontaneously formed organization are different
   interfaces; `C_k`/`CC_k` are seeded, not origins.
4. **Minimal enabling source is not self-maintaining.** `A={a}∪{v_1,…,v_k}` omits
   `b`, is unreparable after damaging `a`, yet generates all extension sites
   from `x0` with `SED=k` (`chain`) or `1` (`flat`). The minimal `RC` core is
   `{a,b}` (size `2`); minimal maintenance and minimal enabling are different
   minimization problems.
5. **Minimal core size is not depth.** `Cyc_r` has minimal core size `r` and
   `MD=0`; `CC_k` has minimal core size `2` and unbounded `MD=SED=k`. Multiple
   disjoint minimal cores also occur (`B_m`-style; exhaustive `3` guarded `n=4`
   worlds), so a single core is not canonical (cf. D2, D4).
6. **Raw-reset interface boundary.** With binary raw damage (`1→0`) and
   single-input-guard MGR, source-SCC seeding yields `SED=MD` in all 90 checked
   worlds. The D6 separation uses a declared damaged value `2` and distinct
   generation/repair rules; if a model has only raw values and one event
   species, generation and repair necessity can coincide. No claim is made
   that `MD` and `SED` differ in every model class.
7. **AND guards break source seeding.** Multi-guard MGR leaves downstream
   AND-cycles unseeded (`9/64`, `1080/4096`); repair closure of sources is not
   generation closure. This is a finite witness that generation reachability
   is not determined by the guard condensation alone, and that `SED` must be
   computed from reachability/ablation, not merely from graph structure.
8. **One-shot `RC` is not robust repair closure.** D2 proves that in guarded
   finite worlds with single-site raw resets no nonempty `Attr(K)` is
   `D`-closed; D6's `RC` results do not contradict or replace that result.
   `RC` quantifies over the all-active profile only; `D`-closure quantifies
   over the entire repair attractor. Under bursts of damage or during repair,
   closure can fail even when `RC` holds (D2 witnesses).
9. **Predicate/ablation relativity (inherited).** D2/D4 showed minimal cores,
   state-ablation cuts, rule-ablation cuts and predicate-encoded cuts are
   different families. D6's `RC`/`MD`/`SED` are relative to the declared site
   universe, event alphabet, damage map, origin and induced-world interface;
   no unindexed "the core" or "the depth" is claimed.

---

## 5. Relation to D2, D3, and prior work

* **D2.** D2's exhaustive ten-world and 64/4,096-architecture study separated
  static closure, `LeakFree`, `RegenerativeClosure`, one-shot repair, robust
  `DClosure`, `GuardLocal/Global` and `Gateway`, and proved the guarded
  finite `D`-closure obstruction and non-uniqueness of minimal cores. D6
  reuses the one-shot repair idea (renamed `RC`), adds exact source-SCC
  minimality for the MGR subclass, and adds the origin-relative enabling
  graph `SED`; it does not re-prove or contradict D2's `D`-closure results.
* **D3.** D3's `SM` is D6's `RC` restricted to binary raw-damage MGR; D3's
  `ESD` is D6's `MD` in that class (exact D3-consistency rows reproduce
  `MD=k/1` and `RC` subset counts `k+1/2^k`). D3 already proved the MGR
  guard-condensation characterization and `C_k/F_k` count separation. D6
  adds: (i) the source-SCC minimal-core characterization and guarded
  `MD≤n−2` sharp bound; (ii) `SED` as a distinct origin-relative depth;
  (iii) the two-mode factorial family separating `MD`, `SED` and `RC` under
  matched counts; (iv) origin, enabling-seed, cycle-core, and raw-reset/AND
  boundaries. D3's supplied-core caveat remains; D6 makes the supply explicit
  through `x0` and exhibits `SED=0` when the origin supplies all sites.
* **Literature comparison (external).** External labels:
  `[primary-read]` = fetched PDF/HTML read for this note (page numbers are
  fetched-PDF pages unless stated); `[metadata]` = journal citation from
  metadata/landing page, not publisher-PDF pagination.

| Source | Exact locator and content used | Relation to D6 |
|---|---|---|
| Dittrich, P. & Speroni di Fenizio, P. (2007), "Chemical Organisation Theory", *Bull. Math. Biol.* 69(4):1199–1231, DOI 10.1007/s11538-006-9130-8; preprint PDF https://users.fmi.uni-jena.de/~dittrich/p/DS2007.pdf (38 pp; read). | **[primary-read]** Def. 3 closed set (p. 6); Def. 6 semi-self-maintaining (p. 7); Def. 8 semi-organisation (p. 8); Def. 10 self-maintaining flux vector `Sv≥0` (p. 8); Lemma 12 (p. 10); Def. 13 organisation = closed + self-maintaining (p. 11); note empty set self-maintaining and full set closed (p. 11). | COT closure/flux self-maintenance is a static whole-set notion, not an event-order repair closure or a depth; D6's `RC` is operational reachability-based and its minimal cores are event-support cores, not COT organisations. No claim that D6 predicates are COT concepts. |
| Montévil, M. & Mossio, M. (2015), "Biological organisation as closure of constraints", *J. Theor. Biol.* 372:179–191, DOI 10.1016/j.jtbi.2015.02.029; preprint PDF https://raw.githubusercontent.com/mmontevil/montevil.org/refs/heads/master/pdf/2015-MM-Organisation-Closure-Constraints.pdf (23 pp; read). | **[primary-read]** Def. 4 (Closure): each constraint `C_i` depends on at least one other and at least one other depends on it; strict closure adds condition 3 that the set cannot be split into two closed sets (pp. 12–13); `C_i` is both dependent and generative (p. 13). | Prior art for mutual dependence and irreducibility; D6's source-SCC/minimal-`RC` cores are inclusion-minimal operational repair sets, not whole-system closure; `Cyc_r`/multiple-core witnesses show minimal sufficient cores can be disjoint (unlike strict closure's non-splitting condition). |
| Steel, M., Hordijk, W. & Smith, J. (2013), "Minimal autocatalytic networks", *J. Theor. Biol.* 332:96–107 [metadata]; arXiv:1212.4450v1 [q-bio.MN], 28 pp, https://arxiv.org/abs/1212.4450v1 (read). | **[primary-read, arXiv pagination]** RAF definition (§2.1, pp. 3–4); irrRAF = no proper nonempty RAF subset (p. 4); Lemma 3.1 F-generation ordering (p. 6); Lemma 4.1 F-generated ⇒ COT organisation, converse fails (pp. 8–9); Theorem 3(i) MIN-RAF NP-complete, (ii) counting sub-RAFs #P-complete (p. 13). | Prior art for non-unique inclusion-minimal sufficient units and hardness of smallest units; D6's `RC` minimal cores are event-support cores in finite worlds, not RAFs, but share the antichain/non-uniqueness phenomenon (`B_m`, cycle cores, D2/D4). |
| Varela, F. G., Maturana, H. R. & Uribe, R. (1974), "Autopoiesis: the organization of living systems, its characterization and a model", *BioSystems* 5(4):187–196, DOI 10.1016/0303-2647(74)90031-8; OCR PDF https://homepages.math.uic.edu/~kauffman/MUV.pdf (10 pp; read, OCR-qualified). | **[primary-read, OCR-qualified]** §3 autopoietic organization as recursive network of productions realizing a unity (p. 2); §2 same organization in different components (p. 2); §8D all participating components necessary but none determinant (p. 6); §9 key condition 6 permitting unproduced components only as necessary permanent constitutive components (p. 7). | Prior art for generative circular closure and rejection of a single determinant component; D6's minimal-core multiplicity and seed/source distinctions give exact finite senses in which formation/enabling necessities differ from maintenance cores. |
| Peng, Z., Linderoth, J. & Baum, D. A. (2022), "The hierarchical organization of autocatalytic reaction networks and its relevance to the origin of life", *PLoS Comput. Biol.* 18(9):e1010498, DOI 10.1371/journal.pcbi.1010498; https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1010498 (read). | **[primary-read]** §2.1 SDAS definition, supported/composite seeds, trophic tiers; explicit scaffolding paragraph: a lower-tier structure can be essential to activate a higher-tier structure while the higher tier is robust to removal of the scaffold; sequential activation of hierarchically organized SDASs. | Primary-literature precedent that activation/enabling hierarchy differs from maintenance hierarchy; D6 formalizes this separation as origin-relative `SED` vs damage-relative `MD`, with exact families where one is `k` and the other `1`. |

**What is not claimed novel.** Autopoietic recursive production, closure of
constraints, COT organisation/self-maintenance, RAF/irrRAF minimal sets
(including non-uniqueness and hardness), SDAS trophic/scaffolding distinction,
and multiple minimal sufficient units all have prior art above. D6's
contribution is the exact three-way operational separation (`RC`, `MD`,
`SED`), the source-SCC minimal-core/sharp-bound theorem in the MGR class, the
matched-count two-mode factorial family, and the exact finite
counterexamples/boundaries. No priority or novelty claim is made; journal
pagination for Dittrich, Steel, Varela and Montévil is from metadata/preprint
where noted.

---

## 6. Verification and commands

Run from `experiments/spontaneous_organization/round3/d_necessity/`:

```bash
python3 d6_study.py
python3 d6_study.py --check
python3 -m pytest -q d6_test.py
python3 d6_verify.py
```

Observed exact outcomes:

- `d6_study.py` writes `data/d6_results.json`; canonical digest
  `8f29e0b69746753c650487f2dce0fcf3d63a1b08ca64a217c0ed6c379c6deb17`.
- `d6_study.py --check`: `PASS` (recomputation equals committed JSON).
- `python3 -m pytest -q d6_test.py`: `13 passed` (exact finite worlds,
  formulas, minimal cores, D3 consistency, digest).
- `d6_verify.py`: `PASS`; `recompute_equals_json: true`; digest matches;
  `26/26` tamper probes rejected; structural validator checks the `n=2,3,4`
  MGR counts `(4,64,4096)`/`(1,27,2401)`, factorial counts, three-mode counts,
  corner formulas/orders, cycle rows and D3 rows.

All arithmetic is integer/Boolean/BFS; no floats, sampling, Monte Carlo or
asymptotic extrapolation. Exhaustive MGR checks cover `n≤4`; mode exhaustive
checks cover `k≤3`; corner/cycle/no-repair families cover `k/r≤8` (and
`k≤6` for minimal-core scans). The `n`- and `k`-parametric formulas in §2 are
proved for all `k`/`n` in their declared classes, with finite checks as
corroboration.

## 7. Scope, residual risks, and open directions

* **Finite and interface-relative.** Everything is exact for declared finite
  deterministic worlds. `RC`, `MD`, `SED` depend on the declared site/event
  alphabet, damage map, origin, and induced-world restriction. No claim that
  these are the only, or canonical, operational definitions of organization.
* **Damage model.** Only single-site one-shot repair from `Collect(A)` is
  used for `RC`/`MD`; bursts of `k>1` damage, robust `D`-closure, weighted
  event costs, stochastic/fair repair and damage that creates sites are open
  (D2's `D`-closure obstruction is preserved, not re-tested on the ternary
  family).
* **Two-mode model assumption.** The `MD`/`SED` separation uses a damaged
  value `2` distinct from raw `0` so that generation (`0→1`) and repair
  (`2→1`) events can differ. With raw reset and shared events, the
  single-input-guard binary check makes `SED=MD`; the appropriate generalization
  under raw reset is a separate interface question. Multi-guard MGR shows
  generation can fail from all repair sources, so `SED` requires reachability
  computation.
* **No asymptotic/physical claim beyond formulas.** `k≤8` runs corroborate,
  but do not replace, the proofs for all `k`. No stochastic, fairness,
  evolutionary-selection, metric, geometric, quantum or gravity claim is
  made; the supplied core `{a,b}` and origin `x0` are explicit, not
  spontaneous-origin constructions.
* **Literature limits.** Primary sources were fetched/read as recorded; OCR
  for Varela et al. is imperfect; some journal pagination is metadata-only;
  no exhaustive systematic review and no external novelty claim.
* **Open redirections.** Set-level/hypergraph `MD` under OR/AND repair
  alternatives (D3 OR counterexample remains open); robust/stochastic repair
  closure depth; representation-invariant/coarse-grained depth; depth under
  generated/adaptive connectivity with matched costs; and rootless unbounded
  depth without a supplied core or seed.

## 8. Summary

1. `RC` is a closure predicate; `MD` is damage-relative repair-support depth
   defined only on `RC` organizations; `SED` is origin-relative
   generation/enabling depth. All three are operationally distinct.
2. In one-event-per-site binary guarded-repair worlds, minimal nonempty `RC` cores
   are exactly source SCCs: guarded minimal core size is at least `2`, all
   sizes `2..n` occur, and guarded `MD≤n−2` (tight). Exhaustive `n≤4` search
   confirms.
3. The two-mode ternary family realizes every `(MD,SED)` corner at identical
   counts, complete `RC` and repair cost `1`; `RC=false` with `SED=k` and
   origin-supplied `SED=0` give further exact counterexamples.
4. Minimal-core size, site/event counts, shortest generation length,
   repair-word length, and raw-reset interface all fail to define or bound
   organizational depth; finite exact witnesses locate each failure.
