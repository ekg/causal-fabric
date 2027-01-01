# E3 — Resource-Constrained Endogenous Scheduling and Causal-Equivalence Classes

*Round 2, Program E (scheduler information and causal histories), subprogram E3.
Governing vision: [`DIRECTION.md`](../../../../DIRECTION.md).*
*Finite exact prototype on the Stage-1 path6/cycle6 calibration worlds plus
negative cases; no audit loop, no physical/quantum/gravity lift, no novelty claim.*

## 0. Orientation record

1. **Conceptual question from `DIRECTION.md`.** Sustained organization must be
   distinguished from an organization that is produced only by external
   selection or an unconstrained global schedule. This lane asks how a
   resource-constrained *endogenous* scheduler — one whose choices are limited
   by resources carried inside the world — changes the reachable organization
   and its causal-equivalence classes. `DIRECTION.md` requires separating
   observable history/interventions, causal realization, and representation,
   and treating event counts as costs rather than clock ticks. Program E asks
   for scheduling-information accounting and the corrected causal-history
   quotient; this subprogram supplies exact resource/scheduling specializations
   and their failure boundaries.
2. **Alternatives and assumptions.** Apparent organization probability or
   rarity can depend on (i) which uniform law is used — enabled events, enabled
   sites, legal histories, or causal-equivalence classes; (ii) how causal
   independence is declared — static read/write footprints vs state-indexed
   operational diamonds; (iii) whether scheduling capacity is private per site,
   shared additively, or serialized through one active site; and (iv) whether
   budgets are never replenished, additive, or order-dependent. We use the
   supplied Stage-1 path6/cycle6 topology and hand-designed rules as calibration
   instruments only; resources are explicitly declared finite models, not
   claimed intrinsic. No global clock, metric, lattice or physical geometry is
   assumed.
3. **Advance, boundary or failure.** Advance: an exact comparison of the four
   uniform laws on path6/cycle6 under three declared resource architectures,
   with the corrected operational causal quotient; a general ordinary-language
   theorem that additive resource accounting commutes with the causal quotient,
   with its two boundary counterexamples (non-additive updates split classes;
   serialization collapses classes and can trap); and an exact resource-
   restricted selection-information sandwich. Boundary results: local budget 1
   is vacuous for disruption-free growth; resource caps can *raise* goal
   probability; equal total budgets have unequal viability; causal class counts
   are independence-relation relative; ever-hit organization is not class
   invariant at full-action L6. Failure would be treating a uniform law or class
   count as intrinsic, ignoring resource architecture, or replacing conceptual
   questions by counts/tests.
4. **Avoiding count/checklist progress.** Test counts, exact enumeration and
   checker passes are validation scaffolding. The content pursued here is the
   structural distinction among scheduler laws and resource architectures, and
   where causal equivalence is preserved or destroyed.
5. **Unresolved and redirection.** Infinite-horizon and growing-system resource
   scaling, renewable/organization-maintained scheduling budgets, local
   implementation costs of trace-uniform laws, and fairness/hit predicates on
   causal prefix lattices remain open. Findings redirect E-lane work toward
   resource budgets that the organization must sustain, and to comparing
   operational vs declared independence relations in other lanes.

## 1. Framework

### 1.1 World and scheduler laws

The calibration world is the Stage-1 intact one-site-write generational world
on path6 and cycle6: `n=6`, initial `(RAW,VAC,RAW,VAC,VAC,VAC) = (1,0,1,0,0,0)`,
events `nucleate_i, grow_i, role_i, catalyze_i, disrupt_i` (24 disruption-free
actions; 30 with disrupt); goal = `>=3 scaffold`, `>=2 role`, and a simple
alternating `SCAFFOLD-ROLE-SCAFFOLD-ROLE` chain of length 4. Topology and rules
are supplied calibration structure, not emergent organization.

For legal fixed-length words `w` over a declared action set:

- **P_UE** (uniform enabled events): `P_UE(w)=1/b(w)` where
  `b(w)=prod_t |En(x_{t-1})|`; self-information `I(w)=log2 b(w)`.
- **P_US** (uniform enabled sites): choose a site uniformly among sites with at
  least one enabled event, then an event uniformly at that site.
- **P_UH** (uniform legal histories): each legal word of the declared length has
  weight `1/|H|`.
- **P_UC** (uniform causal-equivalence classes): each operational causal class
  has equal weight `1/#classes`; a class is goal if its (common) endpoint is a
  goal.

`P_UE` and `P_US` are implementable by local event or site clocks; `P_UH` and
`P_UC` require global counting (word/class enumeration). None is treated as
intrinsic; each is a declared endogenous scheduling law.

### 1.2 Causal equivalence: operational diamonds vs declared footprints

Two adjacent event occurrences `a,b` in a legal word are **operationally
independent at the actual prefix state `s`** iff both two-step orders are
defined and reach the same state (`a;b` and `b;a` both legal with equal
endpoint). Causal classes are the equivalence classes of legal fixed-length
words under adjacent swaps justified by such diamonds. This is the corrected
operational relation: it avoids the Round-1 vacuity defect where events never
co-enabled at a reachable state were vacuously declared independent.

For comparison we also compute the **static read/write footprint** relation
used in Round-1 Lane B: `write(a)!=write(b)`, `write(a) not in reads(b)`,
`write(b) not in reads(a)`. On path6/cycle6 this relation is sound: every
adjacent statically independent pair occurring in a legal word was checked to
be an operational diamond (`0` failures in every scenario, `358`-check suite).
It is conservative, not complete: at some states footprint-overlapping events
still commute contextually. Hence footprint classes refine operational classes;
both are sound quotients, but only the operational relation captures actual
local commutation.

### 1.3 Resource-constrained endogenous scheduler models

All three models keep the scheduler endogenous and exact; resources are part of
the declared world state, and no external planner selects events.

1. **Local per-site activation budgets** `m=(m_0,...,m_5)`. Event at site `i` is
   affordable iff `m_i>0`; firing it writes the composite local value
   `(organisation value, m_i-1)`. This preserves one-site-write and keeps events
   at non-adjacent sites operationally independent. Budget 1 means each site can
   be written at most once.
2. **Shared additive event budget** `g`. State `(x,g)`; event affordable iff
   `g>0`, then `g:=g-1`. The budget is shared but consumption is additive and
   order-independent.
3. **Serialised priority scheduler** (single activation token). At each state
   only events writing the least-index site that has any enabled event are
   authorised; at most one site is active at a time.
4. **Tiny abstract resource-update worlds** delimit the general claims:
   `TwoSiteBitWorld` with independent bits `a: x0:=1`, `b: x1:=1`; no resource,
   additive budget (both decrement `r`), or non-additive update (`a: r:=r+1`,
   `b: r:=2r`).

## 2. Exact results

All values are exact integers or rational `Fraction` strings from
`data/e3_results.json`; only fields named `*_bits_approx` are display floats.

### 2.1 Disruption-free calibration (`P_UE = P_US` per word)

| world, L | words | goal | op classes | goal classes | foot classes | P_UH | P_UE = P_US | P_UC (op) | P_UC (foot) | TV(UE,UH) word | TV(UE,UC) op | vary-I op |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| path 5 | 80 | 10 | 32 | 4 | 32 | 1/8 | 1/8 | 1/8 | 1/8 | 7/20 | 7/16 | 16/32 |
| path 6 | 160 | 35 | 32 | 7 | 32 | 7/32 | 7/32 | 7/32 | 7/32 | 7/20 | 0 | 32/32 |
| cycle 5 | 256 | 26 | 80 | 9 | 80 | 13/128 | 13/128 | 9/80 | 9/80 | 0 | 11/40 | 0/80 |
| cycle 6 | 624 | 212 | 56 | 19 | 184 | 53/156 | 11/32 | 19/56 | 63/184 | 21/208 | 183/896 | 48/56 |

Path 6 L6: all 32 operational classes have size 5 and `P_UE` class mass `1/32`;
class masses agree with `P_UC`, yet `I(w)` varies inside every class and word
`TV(P_UE,P_UH)=7/20`. Cycle 6 L6: operational classes are 56 (sizes `5x16,
10x4, 11x12, 14x2, 15x8, 16x14`), footprint classes are 184 (`1x64,4x80,6x40`);
`512` adjacent contextual commutations are operational diamonds but not
footprint-independent. Endpoint bijection fails on cycle 6 L6 (56 classes vs
32 endpoints; footprint 184 vs 32).

### 2.2 Full actions at fixed horizon (global budget `B=L`)

| world, L | legal words | goal (hit) | P_UE goal (hit) | P_US goal (hit) | P_UH goal (hit) | op classes (goal) | P_UC op | foot classes | hit-mixed classes |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| path 5 | 20942 | 10 (10) | 433/2240000 | 5/629856 | 5/10471 | 1791 (4) | 4/1791 | 2067 | 0 |
| path 6 | 165233 | 225 (275) | 639417/1254400000 (790967/1254400000) | 217/11337408 (73/2834352) | 225/165233 (275/165233) | 6977 (31) | 31/6977 | not computed | 16 |
| cycle 5 | 22960 | 26 (26) | 13/35000 | 13/629856 | 13/11480 | 2217 (9) | 3/739 | 2781 | 0 |
| cycle 6 | 194861 | 706 (836) | 99899/88200000 (19829/14700000) | 289/5668704 (773/11337408) | 706/194861 (836/194861) | 9681 (73) | 73/9681 | not computed | 37 |

`P_UE=P_US` per word holds only disruption-free; with disruptions they differ
(e.g. cycle 6 L6 `TV(P_UE,P_US)=4591690050350077/20872043206560000`). At full
actions `P_UC` can be much larger than `P_UE` because each class gets equal
mass; e.g. path 6 L6 `31/6977 ≈ 0.00444` vs `P_UE ≈ 0.00051`.

### 2.3 Local per-site budget `m=(1,1,1,1,1,1)`

Disruption-free growth is **identical** to unconstrained (legal word counts,
goal counts, class counts, all laws): budget 1 never binds when each site is
written at most once. This is the vacuous-resource negative control.

With all 30 actions, budget 1 binds: a site cannot be disrupted and rewritten.
All terminal histories have length 6 (each site is written exactly once; disrupt
is always affordable at an unwritten site):

| world, L | legal words | goal | P_UE | P_US | P_UH | op classes (goal) | P_UC op | P_UE ratio vs unconstr. | P_UH ratio vs unconstr. |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| path 5 | 2752 | 10 | 1/1260 | 1/11664 | 5/1376 | 115 (4) | 4/115 | 16000/3897 | 10471/1376 |
| path 6 | 4776 | 93 | 19/7560 | 169/349920 | 31/1592 | 94 (11) | 11/94 | 85120000/17264259 | 5122223/358200 |
| cycle 5 | 3440 | 26 | 13/10584 | 13/58320 | 13/1720 | 207 (9) | 1/23 | 625/189 | 287/43 |
| cycle 6 | 7552 | 364 | 37/6048 | 481/349920 | 91/1888 | 186 (28) | 14/93 | 1618750/299697 | 17732351/1332928 |

Thus a resource constraint can *increase* goal probability under every uniform
law (e.g. path 6 L6 `P_UE` from `639417/1254400000 ≈ 0.00051` to
`19/7560 ≈ 0.00251`; `P_UH` from `225/165233 ≈ 0.00136` to `31/1592 ≈ 0.0195`).
Terminal counts: path 4776 (93 goal), cycle 7552 (364 goal), all length 6.

**Single-site zero-budget profile (growth-only).** All six budget vectors with
one zero and five ones have total budget 5, but viability is not determined by
the total:
- path6: fatal sites `{1,2,3,4}`; viable sites `{0,5}` (min events 5).
- cycle6: fatal site `{1}`; viable sites `{0,2,3,4,5}` (min events 5).
At zero-budget site 1, the initial state has 0 enabled events (the sole
nucleation site is blocked); at other fatal sites events occur but no goal
exists. Reachable-state counts: path zero sites `[0..5]` = `[32,1,4,10,22,46]`;
cycle = `[32,1,32,46,50,46]`.

### 2.4 Shared additive global budget

Exact equality with the unconstrained fixed-length slice is verified for:
- growth-only L6 with budget 6: summary and operational partition digest equal
  (`32` classes; `P_UC=7/32` path, `19/56` cycle; partition sha256 match);
- full-action L5 with budget 5: summary and operational partition digest equal
  (`1791` classes path, `2217` cycle; `P_UC` match);
- full-action L6 with budget 6: summary equal (same fixed-length law as 2.2).

This confirms the additive-budget preservation theorem on the calibration
worlds; shared writable arithmetic need not destroy operational diamonds.

### 2.5 Serialised single-active-site priority scheduler

Growth-only L5/L6 (legal words shrink; every operational class is a singleton):

| world, L | words | goal | P_UE=P_US | P_UH=P_UC |
|---|---:|---:|---:|---:|
| path 5 | 16 | 2 | 1/8 | 1/8 |
| path 6 | 32 | 7 | 7/32 | 7/32 |
| cycle 5 | 16 | 2 | 1/8 | 1/8 |
| cycle 6 | 40 | 14 | 11/32 | 7/20 |

Path goal probabilities happen to coincide with the unconstrained values while
cycle L5 `P_UE` changes from `13/128` to `1/8` and cycle L6 `P_UH/P_UC` change
from `53/156`, `19/56` to `7/20`; there is no general invariance either way.

Full actions: the least-index site 0 always has `disrupt_0` enabled, so priority
serialisation loops forever on `disrupt_0`: for L5 and L6 there is exactly one
legal word (`disrupt_0^L`), zero goal words, one singleton class, and goal
probability `0` at every horizon. Serialising the scheduler can therefore
prevent organization altogether.

### 2.6 Abstract negative-case worlds

- **SB0 enabling vacuity.** One site, `a:0->1`, `b:1->2`, initial `0`:
  `ab` legal, `ba` illegal; `a,b` are never co-enabled. The naive global
  relation "commute at every co-enabled state" is vacuously true for `(a,b)`
  and would put `ba` in the same trace as `ab`; operational independence at
  state 0 is false; operational class count is 1. Matches shared benchmark
  `SB0_enabling_vacuity` exactly.
- **Two-site independent bits.** No resource: `ab` and `ba` legal, one class of
  size 2, endpoint `(1,1)`. Additive budget (initial `r=2`, decrement by 1):
  endpoints `(1,1), r=0`, still one class of size 2 (2 diamond checks).
  Non-additive update (initial `r=1`, `a:r:=r+1`, `b:r:=2r`): both words legal
  but endpoints `r=4` and `r=3`, zero operational diamonds, two singleton
  classes. Organization endpoints agree; resource dynamics alone splits the
  causal class.

### 2.7 Selection-information sandwich under resource constraints

For every goal-bearing scenario, with `p=P_UE(G)`, `N_G` goal words and
`b_min=min_{w in G} b(w)`, the exact identity `N_eff = p*b_min` satisfies
`1 <= N_eff <= N_G` (equivalent to
`log2(1/p) <= log2 b_min <= log2(1/p)+log2 N_G`; a finite corollary of
Round-1 Theorem 1, no novelty claimed):

| scenario | p = P_UE | b_min | c=log2 b_min (bits approx) | I_sel=log2(1/p) (bits approx) | N_eff exact |
|---|---:|---:|---:|---:|---:|
| path growth L6 | 7/32 | 64 | 6.000000 | 2.192645 | 14 |
| cycle growth L6 | 11/32 | 512 | 9.000000 | 1.540568 | 176 |
| path full L6 | 639417/1254400000 | 250880 | 17.936638 | 10.937953 | 639417/5000 |
| cycle full L6 | 99899/88200000 | 490000 | 18.902422 | 9.786093 | 99899/180 |
| path LB1 full L6 | 19/7560 | 20160 | 14.299208 | 8.636243 | 152/3 |
| cycle LB1 full L6 | 37/6048 | 20160 | 14.299208 | 7.352789 | 370/3 |
| path priority growth L6 | 7/32 | 32 | 5.000000 | 2.192645 | 7 |
| cycle priority growth L6 | 11/32 | 32 | 5.000000 | 1.540568 | 11 |

All exact sandwich inequalities hold (`358`-check verifier; `1<=N_eff<=N_G`).
If a resource budget excludes all goal histories (e.g. total budget `<5`), then
`p=0` and selection information is infinite: no endogenous scheduler can reach
the goal without changing the resource model. Local budget 1 raises `p`, hence
lowers `I_sel`, but minimal plan information `c` can remain much larger than
`I_sel`; there is no monotone "more constraint = more scheduler information"
principle (the hard B<5 cap gives infinity, while LB1 reduces it).

## 3. Ordinary-language theorem and counterexamples

### Theorem 1 (Additive resource accounting commutes with the causal quotient)

Let `W` be a finite local-event world with the state-indexed operational diamond
relation. Suppose a resource counter `r` (initial `R`) is updated by an
order-independent additive cost `c(e) >= 0` for each event `e`; an event is
affordable at `r` iff `r >= c(e)`. Then:

1. whenever two events `a,b` form an operational diamond at a state `s` without
   the counter, they form an operational diamond at `(s,r)` whenever both are
   affordable, because both orders end at the same organisation state and the
   same remaining counter `r - c(a) - c(b)`;
2. any legal word whose total cost is at most `R` has every prefix affordable;
   every linearization of its causal class has the same event multiset and hence
   the same total cost, so all linearizations remain legal and affordable;
3. consequently, the operational causal classes of resource-feasible words are
   exactly the trace classes of `W` restricted to feasible words. Fixed-horizon
   `P_UE`, `P_US`, `P_UH` and `P_UC` over feasible words are therefore the
   unconstrained laws restricted to the feasible slice.

*Proof in ordinary language.* Adjacent swaps preserve the multiset of events
and therefore the total nonnegative cost; since every prefix of a word has cost
at most its total, a feasible word's prefixes are all affordable. The two orders
of an independent pair change the counter by the same sum, so the diamond
survives. Nothing else in the operational relation changes. QED.

*Boundary.* The theorem needs order-independent additive accounting. If the
resource update depends on order (`a:r:=r+1`, `b:r:=2r`) both orders can remain
legal but end in different resource states, so the class splits (two-site
counterexample above). If a resource serialises access, classes collapse
(Theorem 2). Exact path6/cycle6 checks: global budget 5/6 preserves partition
digests and `P_UC` (Section 2.4).

### Theorem 2 (Serialising the scheduler degenerates causal equivalence)

If at every reachable state all authorised events write the same site (one
active site at a time) and no two same-site enabled events commute, then no
operational diamond exists between distinct enabled events; every legal word is
its own causal class, so uniform trace-class probability equals uniform-history
probability. If the priority rule always exposes an always-enabled no-op action
at the active site, a deterministic priority serialisation can trap the world
away from organization forever.

*Proof in ordinary language.* A diamond requires two events both enabled at the
state and two legal orders with equal endpoint. With only one active site, all
enabled events write that site; they either disable one another or change the
same value differently, so no pair forms a diamond. Each word is alone in its
class. If the active site has a self-looping no-op event (here `disrupt_0` at
state `(1,0,1,0,0,0)` then `(0,0,1,0,0,0)`), the priority scheduler fires it
forever. QED.

Exact witness: all priority growth classes are singletons; priority full-action
L5/L6 has the unique word `disrupt_0^L` and zero goal probability.

### Theorem 3 (Resource-restricted selection-information sandwich)

For any finite resource-constrained world with feasible history set `H_R` and
goal subset `G_R`, under `P_UE` with full support on `H_R` and `p=P_UE(G_R)`:
if `p>0`, any scheduler distribution `Q` on `H_R` with `Q(G_R)=1` has
`D_KL(Q||P_UE) >= log2(1/p)`, and `log2(1/p) <= c <= log2(1/p)+log2 N_G`,
where `c=min_{w in G_R} I(w)` and `N_G=|G_R|`; exact certificate
`1 <= p*b_min <= N_G` with `N_eff=p*b_min`. If `G_R` is empty, `p=0`, the
lower bound is infinite, and no admissible scheduler succeeds without changing
the resource model.

*Proof.* Conditioning on `G_R` gives the KL lower bound; `p=sum_{w in G_R}
2^{-I(w)}` gives `2^{-c} >= p` and `p >= N_G 2^{-c}`. This is the finite
Round-1 selection bound applied to the resource-restricted history set; no
novelty is claimed for the KL identity.

### Counterexamples (ordinary language, exact witnesses)

- **C1 — "A cap on scheduling resources lowers organization probability."**
  False. Local budget 1 with all actions raises `P_UE` and `P_UH` at L5 and L6
  on both path6 and cycle6 (ratios in Section 2.3; e.g. path6 L6 `P_UE` ratio
  `85120000/17264259`, `P_UH` ratio `5122223/358200`). Restricting a scheduler
  can remove disruptive failure tails.
- **C2 — "A per-site cap of one activation is a real resource constraint for
  generational growth."** False on disruption-free path6/cycle6: every site is
  written at most once, so the constrained world is identical to the
  unconstrained one. Negative control.
- **C3 — "A shared resource register must destroy causal equivalence because
  its footprint overlaps every event."** False for additive accounting: the
  diamonds survive and class partitions/digests and `P_UC` are exactly
  unchanged. Non-additive updates split a class; serialisation collapses it.
  Resource *architecture*, not mere sharing, determines causal structure.
- **C4 — "Causal class counts are intrinsic to a world."** False. Cycle6 L6
  has `56` operational classes vs `184` static-footprint classes
  (`P_UC=19/56` vs `63/184`); footprint classes refine operational classes.
  Both relations are sound; the class quotient depends on the declared
  independence/representation.
- **C5 — "Causal equivalence preserves hit/fairness status along histories."**
  False at full-action L6: `16` (path) and `37` (cycle) operational classes mix
  linearizations that reach the goal at some prefix with linearizations that do
  not, even though final endpoint goal is invariant. Ever-hit organization and
  fairness must be defined on the causal prefix/transition system, not read off
  a single linearization.
- **C6 — "Equal total budget implies equal viability."** False: all single-site
  zero budgets total 5, but path6 fatal sites are `{1,2,3,4}` vs viable
  `{0,5}`, and cycle6 fatal site `{1}` vs viable `{0,2,3,4,5}`. Total resource
  is not a sufficient scalar; placement matters.
- **C7 — "One scalar goal probability identifies the scheduling law."** False:
  path6 L5 all four laws have goal probability `1/8` yet
  `TV(P_UE,P_UH)=7/20` and `TV(P_UE,P_UC)=7/16`; path6 L6 class masses agree
  but word TV is `7/20`; priority cycle6 L6 has `P_UE=P_US=11/32` vs
  `P_UH=P_UC=7/20`.
- **C8 — "Serialising the scheduler preserves causal histories."** False:
  priority growth L6 has every class singleton; priority full-action traps
  forever with goal probability 0.
- **C9 — "Independence can be read off global co-enablement."** False: SB0's
  `a:0->1`, `b:1->2` are never co-enabled, so the naive global relation marks
  them independent, yet `ab` is legal and `ba` is not. Operational diamonds at
  the actual state avoid this.

## 4. Prior art (primary sources read; no novelty claims)

- **E. M. Clarke, O. Grumberg, M. Minea, D. Peled (1999)**, "State space
  reduction using partial order techniques", *Int. J. Softw. Tools Technol.
  Transf.* 2:279–287. Read §3 p. 281: transitions `α,β` are independent if for
  every state `s`: enabledness (`α,β ∈ enabled(s)` implies each remains enabled
  after the other) and commutativity (`α(β(s))=β(α(s))`); the definition
  explicitly allows independent transitions to enable one another. Used for
  the operational independence notion and its relation to partial-order
  reduction. URL:
  https://www.cs.cmu.edu/~emc/papers/Papers%20In%20Refereed%20Journals/Space%20Reduction%20Using%20Partial%20Order%20Techniques.pdf
- **D. Lugiez, P. Niebert, S. Zennou (2002)**, "Dynamic Bounds and Transition
  Merging for Local First Search", SPIN 2002 workshop. Read §2.1–2.2 PDF
  pp. 4–6: independent diamond (ID: `s -a-> s1 -b-> s2` implies
  `s -b-> s1' -a-> s2`) and forward diamond (FD), asynchronous transition
  systems, Mazurkiewicz trace equivalence generated by fixed independence, and
  traces as labeled partial orders with linear extensions. URL:
  https://www.spinroot.com/spin/Workshops/ws02/niebert.pdf
- **M. Nielsen, G. Winskel (1995)**, "Petri Nets and Bisimulations", BRICS
  Report RS-95-4, §1.3 pp. 7–8 (PDF pp. 9–10). Read the asynchronous transition
  system definition `(S,i,E,I,tran)`: `I` irreflexive symmetric on events;
  axiom (3) backward diamond and axiom (4) coherence (forward diamond); coherent
  ATS and independence squares. Used for the standard diamond semantics by
  which our state-indexed operational relation is motivated. URL:
  https://www.brics.dk/RS/95/4/BRICS-RS-95-4.pdf
- **S. Abbes, J. Mairesse (2015)**, "Uniform and Bernoulli measures on the
  boundary of trace monoids", *J. Combin. Theory Ser. A* 135:201–236, DOI
  10.1016/j.jcta.2015.05.003, arXiv:1407.5879. Read Introduction and §2.1–2.3:
  trace monoid `M(Σ,I)` for a fixed independence pair; length-`n` uniform trace
  measures are not consistent across `n`; existence of a unique uniform
  probability measure on the boundary of an irreducible trace monoid; Bernoulli
  measures and Möbius valuations. Supports treating our fixed-length `P_UC` as
  a declared finite-level trace-uniform law, not a canonical infinite-horizon
  measure. URL: https://arxiv.org/abs/1407.5879
- **B. Bond, L. Levine (2016)**, "Abelian networks I. Foundations and
  examples", *SIAM J. Discrete Math.* 30(2):856–874, DOI 10.1137/15M1030984,
  arXiv:1309.3445. Read §2 Definitions 2.1–2.2 (abelian processor/network;
  order of input letters does not change final state/output counts), §4.3
  Definition 4.5 (odometer), Theorem 4.6 (abelian networks have order-
  independent halting/final-state/run-time properties) and Lemma 4.7 (local
  abelianness implies global abelianness). Supports the general theme that
  commuting local updates preserve outcomes; our additive resource theorem is a
  simple special case, not a new abelian-network result. URL:
  https://arxiv.org/abs/1309.3445
- **J. Beauquier, P. Blanchard, J. Burman, R. Guerraoui (2015)**, "The Benefits
  of Entropy in Population Protocols", OPODIS 2015, LIPIcs 46, Article 21,
  pp. 21:1–21:15, DOI 10.4230/LIPIcs.OPODIS.2015.21. Read Definition 5
  (`T`-random adversary/schedules), Definition 6 (optimal entropy rate), and
  Proposition 7 p. 21:6: a finite-state protocol solving a problem under
  1-random schedules also solves it under `T`-random schedules for some `T<1`.
  Context for scheduler-information/randomness robustness; not imported as a
  theorem here. URL:
  https://drops.dagstuhl.de/storage/00lipics/lipics-vol046-opodis2015/LIPIcs.OPODIS.2015.21/LIPIcs.OPODIS.2015.21.pdf
- **U. Fahrenberg, L. Juhl, K. G. Larsen, J. Srba (2011)**, "Energy Games in
  Multiweighted Automata", ICTAC 2011, LNCS 6916, pp. 95–115. Read §1–2
  pp. 1–5: weighted transition systems with integer weight vectors; energy
  games with lower and (weak) upper bounds on accumulated weight; resource-
  constrained reactive systems framing; reductions and complexity results.
  Context for bounded-resource transition systems; our local/global budget
  wrappers are elementary finite specializations, not energy-game results.
  URL: https://ulifahrenberg.github.io/Research/2011/fahrenberg11-egm.pdf
- **S. Larroze-Jardiné, G. Point, I. Walukiewicz (2024)**, "Revisiting Stateful
  Partial-Order Reduction", arXiv:2411.16921v1 (a Springer chapter listing with
  DOI 10.1007/978-3-032-22749-2_19 is a search lead, not independently venue-
  verified). Read §1–5: por-equivalence, Mazurkiewicz trace
  equivalence via disjoint domains, and the NP-hardness of the `IFS` oracle /
  no polynomial improvement unless P=NP. Context for why trace-optimal
  exploration and trace-uniform accounting are not generally local or cheap;
  no complexity claim about our small calibration worlds is made. URL:
  https://arxiv.org/abs/2411.16921
- **Internal prior work.** Round-1 Lane B Team 1 (`lanes/b_scheduling/`):
  selection-information sandwich, path6/cycle6 calibration, fairness failures;
  Round-1 Team 2 note and adversarial review LH-1 (trace-independence
  vacuity block); Round-2 E2
  (`notes/spontaneous_organization/round2/E2_selection_attribution.md`):
  corrected operational independence, attribution profile, and the explicit
  open interface "resource-constrained endogenous scheduling". Shared benchmark
  values `SB0_enabling_vacuity` and `SB1_stage1_path6_cycle6` from
  `experiments/spontaneous_organization/round2/common/verification_core.py`
  are reproduced exactly (crosswalk in `data/e3_results.json`). `SB4` was not
  recomputed here.

## 5. Reproduction and validation

Run from this directory:

```bash
python3 run_study.py        # ~94 s; writes data/e3_results.json (~645 KB)
python3 check_e3.py         # independent DP + literal swap-closure checks: 358 passed, 0 errors
python3 -m pytest -q test_e3.py   # 11 passed
```

`check_e3.py` recomputes fixed-horizon `P_UE/P_US/P_UH` by state-distribution
dynamic programming (not word enumeration), recomputes operational class counts
by literal swap closure on the growth and local-budget worlds, verifies exact
rational identities, refinement, global-budget invariance and negative-case
witnesses, and scans for undocumented floats. `data/e3_results.json` is the
single generated data artifact; all leaves are exact integers/strings except
`*_bits_approx` and `runtime_seconds_approx`.

## 6. Scope limits and residual risks

- Calibration only: supplied path6/cycle6 topology and hand-designed local
  rules; none of these results is evidence of spontaneous organization or
  emergent geometry.
- Resource models are three declared architectures plus tiny abstract boundary
  worlds; they are not an exhaustive taxonomy. Renewable or organization-
  maintained budgets (where the organization must sustain its own scheduling
  capacity) are not simulated on path6/cycle6; this is the natural next step and
  is left open.
- Operational causal classes are computed over fixed-length legal words via
  local diamond swaps; congruence under arbitrary prefix/extension and
  infinite-horizon trace laws are not established. Uniform finite-level trace
  classes are not a consistent boundary measure (Abbes–Mairesse).
- Static read/write footprint independence was verified sound (0 diamond
  failures) on the tested scenarios but is not complete for state-indexed
  commutation, and its soundness is model-relative; class counts are therefore
  reported under both relations.
- The selection-information sandwich is a finite corollary of Round-1 Theorem 1;
  no novelty is claimed for the KL identity, trace theory, diamond semantics,
  abelian networks or energy games. No Lean formalization was produced (the
  task requested an ordinary-language theorem/counterexample and no audit loop).
- Peer files `attribution.py` (E2) and `scheduler_checks.py` (E4) in this shared
  directory pre-existed this subprogram and were not modified. No physical,
  quantum, gravitational, agency or evolutionary-selection claim is made.

## 7. Changed files

- `experiments/spontaneous_organization/round2/e_scheduler_information/e3_core.py`
- `experiments/spontaneous_organization/round2/e_scheduler_information/run_study.py`
- `experiments/spontaneous_organization/round2/e_scheduler_information/check_e3.py`
- `experiments/spontaneous_organization/round2/e_scheduler_information/test_e3.py`
- `experiments/spontaneous_organization/round2/e_scheduler_information/data/e3_results.json`
- `experiments/spontaneous_organization/round2/e_scheduler_information/E3_README.md`
- `experiments/spontaneous_organization/round2/e_scheduler_information/E3_MANIFEST.json`
- `notes/spontaneous_organization/round2/E3_resource_constrained_scheduling.md`
