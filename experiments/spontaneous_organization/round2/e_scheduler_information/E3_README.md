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
   with the corrected operational causal quotient; a corrected ordinary-language
   theorem that additive resource accounting preserves feasibility, endpoints,
   remaining budgets and the operational causal quotient on the feasible slice,
   together with the corrected explicit raw/normalized law definitions and five
   witnesses:
   **Counterexample 1/6 vs 1/5** showing restriction fails with `Q=1` and
   nonconstant `rho`, **Counterexample 1/2 vs 1/2** showing an affordable-set
   change is not sufficient when `rho=2` is constant and `Q=1`,
   **Counterexample site branching** showing constant event-count `rho_UE` and
   constant site-count `rho_site` omit within-site `P_US` selection (P_US
   `1/2,1/2` vs conditioned `1/3,2/3`), **Counterexample early termination**
   showing constant `rho=2` with budgeted completion mass `Q=2/3<1` separates raw
   sequential weights (`1/3,1/3`) from conditioned (`1/2,1/2`) even though
   normalized sequential weights agree, and **Counterexample C14 restricted
   path6 horizon/budget 5** where `Q=Z=1/2`, raw unrestricted UE weight `1/6`,
   normalized/conditioned weight `1/3`, and `rho=1` separate the named raw and
   normalized identities from the mixed `q=P^cond*rho` reading (which would
   assert `1/6=1/3`); plus the two boundary counterexamples
   (non-additive updates split classes; serialization collapses classes and can
   trap); and an exact normalized fixed-horizon resource-restricted
   selection-information sandwich (with the explicit C13/C14 raw-product
   boundary). Boundary results: local budget 1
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

For legal fixed-length words `w` over a declared action set, write `E_t(w)` for
the unrestricted enabled-event set at the prefix state before step `t+1`,
`S_t(w)` for the enabled sites, and `E_{e,t}(w)` for the enabled events at the
site of the symbol `e_t`.

- **P^raw_UE** (uniform enabled events, raw weight): on a declared base world
  at fixed horizon `L` with base-legal length-`L` words `H_L`, the *raw
  unrestricted per-word weight* is `P^raw_UE(w)=1/B^raw_UE(w)` with
  `B^raw_UE(w)=prod_t |E_t(w)|`. The sum over all of `H_L` is the unrestricted
  horizon-reaching mass (`1` when no unrestricted branch stops before `L`,
  `<1` when early dead ends exist). For a resource-budgeted world on that base
  world let `H_L^R subset H_L` be the feasible horizon-`L` slice (resource-
  legal length-`L` words). The *feasible-slice unrestricted mass* is
  `Z_UE=sum_{w in H_L^R} P^raw_UE(w) <= 1`: the probability that an
  unrestricted local-clock run both reaches length `L` **and** stays within
  the declared resource budget at every prefix (reaches horizon **within
  budget**). `Z_UE` is **not** the bare probability of reaching horizon `L`;
  in C10 the unrestricted base reaches `L=2` on every branch (horizon mass
  `1`) yet `Z_UE=5/6<1` because `1/6` raw mass violates the budget. `Z_L` is
  also not the budgeted sequential completion mass `Q_L` below: they refer to
  different laws (unrestricted prefix counts `|E_t|` vs budgeted affordable
  counts `|A_t|`) and different events (reaches horizon within budget vs
  budgeted selection can take all `L` steps without early termination), so
  `Z_L` and `Q_L` need not be equal (C10: base horizon mass `1`, `Z=5/6`,
  `Q=1`; C11 `Z=1/2,Q=1`; C12 `Z_UE=2/3,Z_US=3/4,Q=1`; C13 `Z=1/3,Q=2/3`;
  C14 `Z=Q=1/2`). The exact condition `Z_L=1` is that every unrestricted
  branch reaches horizon `L` and stays resource-feasible through `L` (no
  early dead-end and no within-horizon budget violation). The *normalized
  conditional unrestricted law* is `P^cond_UE(w)=P^raw_UE(w)/Z_UE`
  (`Z_UE>0`) — the unrestricted law conditioned on feasible-slice membership
  (within-budget horizon), not on budgeted sequential completion `Q_UE`. When
  `Z_UE=1`, `P^cond_UE=P^raw_UE=1/B^raw_UE(w)`. Its self-information is
  `I_UE(w)=-log2 P^cond_UE(w)=log2(Z_UE*B^raw_UE(w))`.
- **P^raw_US** (uniform enabled sites): choose a site uniformly among sites with
  at least one enabled event, then an event uniformly at that site; the raw
  unrestricted per-word weight is
  `P^raw_US(w)=prod_t 1/(|S_t(w)|*|E_{e_t,t}(w)|)`, with feasible-slice
  unrestricted mass `Z_US=sum_{w in H_L^R} P^raw_US(w)` (same within-budget
  horizon event under the site-uniform raw law; likewise not the bare
  horizon-reaching probability and not `Q_US`, and may differ from `Z_UE`,
  e.g. C12 `Z_UE=2/3,Z_US=3/4`) and
  `P^cond_US(w)=P^raw_US(w)/Z_US`.
- **P_UH** (uniform legal histories): each legal word of the declared length has
  weight `1/|H|`.
- **P_UC** (uniform causal-equivalence classes): each operational causal class
  has equal weight `1/#classes`; a class is goal if its (common) endpoint is a
  goal.

For a resource-budgeted world on a declared base world, write `A_t(w)` for the
affordable enabled-event set at budgeted prefix `(s_t,r_t)`, `S_A,t(w)` for the
affordable enabled sites and `A_{e,t}(w)` for the affordable enabled events at
the site of `e_t`. The *raw sequential subprobability weights* are
`q_UE(w)=prod_t 1/|A_t(w)|` and
`q_US(w)=prod_t 1/(|S_A,t(w)|*|A_{e,t}(w)|)`; their sums over the feasible
horizon-`L` slice `H_L^R` are the *budgeted completion masses*
`Q_UE=sum_w q_UE(w) <= 1` and `Q_US=sum_w q_US(w) <= 1` (probability the
budgeted local selection can take all `L` steps without early termination,
under budgeted selection), which are `<1` whenever positive probability stops
before the horizon (no affordable enabled event at some prefix, or a dead-end
state with no enabled event). `Q_L` is a different probability from `Z_L`:
`Z_L` is the mass of the unrestricted raw law on the feasible slice `H_L^R`
(reaches horizon within budget), while `Q_L` is the mass of the budgeted
sequential law (budgeted completion); they refer to different laws and
different events and need not be equal (C10: `Z=5/6,Q=1`; C13: `Z=1/3,Q=2/3`;
C14: `Z=Q=1/2`). The *normalized sequential fixed-horizon law* is
`q_UE(w)/Q_UE` or `q_US(w)/Q_US` (`Q>0`), not the raw subprobability.
Separately, on the same feasible slice `H_L^R` (the resource-legal length-`L`
words) the declared base world supplies raw unrestricted per-word weights
`P^raw_UE(w)`, `P^raw_US(w)` with feasible-slice masses
`Z_UE=sum_{w in H_L^R} P^raw_UE(w)`, `Z_US=sum_{w in H_L^R} P^raw_US(w)`, and
normalized conditional unrestricted laws `P^cond_UE(w)=P^raw_UE(w)/Z_UE`,
`P^cond_US(w)=P^raw_US(w)/Z_US`. The exact relations among these four objects
are Theorem 1(4); see C10-C14 below. In the tables, a column labelled
`P_UE`/`P_US` reports the normalized fixed-horizon law of the reported world
(`P^cond` for unrestricted scenarios, `q/Q` for budgeted scenarios); raw
masses/weights are reported with `_raw` or `q` labels.

With the normalized sequential law `q^norm_UE(w)=q_UE(w)/Q_UE`, the selection
information is `I^norm_UE(w)=-log2 q^norm_UE(w)=log2(Q_UE*B^seq_UE(w))`, where
`B^seq_UE(w)=prod_t |A_t(w)|` is the sequential prefix branch product, not the
raw prefix `log2 B^seq_UE(w)`; the two differ by `log2 Q_UE<0` when the process
terminates early (Theorem 3).

*Local-clock scope.* Sequential budgeted selection — the raw weights `q_UE`,
`q_US` — is implementable by local event or site clocks **up to stopping at the
fixed horizon or at early termination**: at each step a local event/site clock
chooses uniformly among affordable enabled events/sites, and a path that stops
early contributes no length-`L` word. Two distinct global renormalizations
must not be conflated: (i) conditioning budgeted sequential completion —
dividing the raw budgeted weights by the budgeted completion mass
`Q_UE`/`Q_US` (probability the budgeted selection takes all `L` steps without
early termination) to obtain the normalized fixed-horizon law `q/Q`; and
(ii) conditioning unrestricted feasible-slice membership (reaches horizon `L`
within budget at every prefix) — dividing the unrestricted raw law by its
feasible-slice mass `Z_UE`/`Z_US` to obtain `P^cond=P^raw/Z`. Both require a
global mass and are global post-selection/renormalization steps, not a local
online clock, and `Q_L` and `Z_L` need not agree (C10, C13). `P_UH` and
`P_UC` likewise require global counting (word/class enumeration). None is
treated as intrinsic; each is a declared endogenous scheduling law.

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
`write(b) not in reads(a)`. On the unconstrained path6/cycle6 baseline
scenarios every adjacent statically independent pair occurring in a legal word
was checked to be an operational diamond (`0` failures in the baseline
cross-check suite; `check_e3.py` currently runs `818` checks). This soundness is **not** preserved by
the serialised priority scheduler: its growth-L6 worlds have `32` (path6) and
`40` (cycle6) static-footprint independence failures because priority can
disable an event that static footprints mark independent. The static relation
is conservative, not complete: at some states footprint-overlapping events
still commute contextually. Hence footprint classes refine operational classes
on the baseline worlds; both are declared quotients, but only the operational
relation captures actual local commutation across scheduler restrictions.

### 1.3 Resource-constrained endogenous scheduler models

All three models keep the scheduler endogenous and exact; resources are part of
the declared world state, and no external planner selects events.

1. **Local per-site activation budgets** `m=(m_0,...,m_5)`. Event at site `i` is
   affordable iff `m_i>0`; firing it writes the composite local value
   `(organisation value, m_i-1)`. This preserves one-site-write and keeps events
   at non-adjacent sites operationally independent. Budget 1 means each site can
   be written at most once.
2. **Shared additive event budget** `g` with declared event costs `c(e)>=0`.
   State `(x,g)`; event affordable iff `g>=c(e)`, then `g:=g-c(e)`. The
   calibration scenarios below use unit costs `c(e)=1` and budget equal to the
   fixed horizon; **Counterexample 1/6 vs 1/5** uses costs `1,1,2,2` with budget
   `3` and horizon `2`; **Counterexample 1/2 vs 1/2** uses costs `1,1,1,2` with
   budget `2` and horizon `2`; **Counterexample site branching** uses two events
   `a` (cost `1`), `b` (cost `2`) at site 0 and one event `c` (cost `1`) at
   site 1, budget `1`, horizon `1`; **Counterexample early termination** uses
   independent one-shot events `a,b` (cost `1`) and `c` (cost `2`), budget `2`,
   horizon `2`; **Counterexample C14 restricted path6** uses the declared action
   subset `{catalyze_3, grow_0, grow_2, nucleate_1, role_2, role_4}` of the
   path6 growth-only world at horizon `5` with unit costs and budget `5` (the
   budget never binds before the horizon; dead-end prefixes give budgeted
   completion `Q=1/2` and feasible-slice unrestricted mass `Z=1/2`, with base
   horizon mass also `1/2`).
   The budget is shared but consumption is additive and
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
Throughout §2 the `P_UE`/`P_US` table values are the normalized fixed-horizon
law of the reported world (for the calibration rows `Z_UE=Z_US=Q_UE=Q_US=1`, so
raw, normalized and conditioned weights coincide; among the counterexample rows
C13 and C14 are those with `Q<1`, while all of C10-C14 have `Z<1`:
C10 `Z=5/6,Q=1` though the base world reaches `L=2` on every branch;
C11 `Z=1/2,Q=1`; C12 `Z_UE=2/3,Z_US=3/4,Q=1`; C13 `Z=1/3,Q=2/3`;
C14 `Z=Q=1/2`). Raw sequential masses are reported in `*_raw` fields with
`completion_mass_Q_*` in the JSON; feasible-slice unrestricted masses `Z_L`
are reported under `feasible_slice`/`Z_*` fields and in the compact
`horizon_vs_feasible_mass_distinction` witness block.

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

These calibration scenarios have unit cost and `budget = horizon`, so every
fixed-length legal word is feasible; equality here exercises preservation of
operational classes and `P_UC`, not a general restriction of selection laws.
Exact equality with the unconstrained fixed-length slice is verified for:
- growth-only L6 with budget 6: summary and operational partition digest equal
  (`32` classes; `P_UC=7/32` path, `19/56` cycle; partition sha256 match);
- full-action L5 with budget 5: summary and operational partition digest equal
  (`1791` classes path, `2217` cycle; `P_UC` match);
- full-action L6 with budget 6: summary equal (same fixed-length law as 2.2).

This confirms the operational-class/`P_UC` part of the additive-budget theorem
on these calibration worlds; shared writable arithmetic need not destroy
operational diamonds. It does **not** show that `P_UE`/`P_US` are the
unconstrained laws restricted to the feasible slice: **Counterexample 1/6 vs
1/5** in Section 3 refutes that general claim, **Counterexample 1/2 vs 1/2**
shows an affordable-set change can leave the conditioned law unchanged when
`rho=2` is constant and `Q=1`, **Counterexample site branching** shows constant
event-count and site-count ratios do not control within-site `P_US` selection,
and **Counterexample early termination** shows constant `rho` with `Q<1`
separates raw from normalized equality. The exact condition is Theorem 1(4).
`P_UH`/`P_UC` do coincide with the conditioned restrictions.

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

For every goal-bearing scenario, work with the normalized sequential
fixed-horizon law `q^norm_UE(w)=q_UE(w)/Q_UE` on `H_L^R` (this is the `P_UE`
column of the tables; when `Q_UE=1` it coincides with the raw sequential weight
`q_UE(w)`) and its selection information
`I^norm_UE(w)=-log2 q^norm_UE(w)=log2(Q_UE*B^seq_UE(w))`, where
`B^seq_UE(w)=prod_t |A(s_t,r_t)|` is the sequential prefix branch product. With
`p=q^norm_UE(G)`, `N_G=|G|` goal words and
`b_min=min_{w in G} 2^{I^norm_UE(w)}=min_{w in G} 1/q^norm_UE(w)=Q_UE*min_{w in G} B^seq_UE(w)`,
the exact identity `N_eff = p*b_min` satisfies `1 <= N_eff <= N_G`,
equivalently `1/b_min <= p <= N_G/b_min` or
`log2(1/p) <= log2 b_min <= log2(1/p)+log2 N_G`; a finite corollary of
Round-1 Theorem 1, no novelty claimed. When `Q_UE=1` (all rows below except
C13 and C14), `b_min` is the raw sequential prefix branch product; when
`Q_UE<1` the normalization factor is essential:

| scenario | p = q^norm_UE | b_min | N_G | exact interval `1/b_min <= p <= N_G/b_min` | c=log2 b_min (bits approx) | I_sel=log2(1/p) (bits approx) | N_eff exact |
|---|---:|---:|---:|---|---:|---:|---:|
| path growth L6 | 7/32 | 64 | 35 | `1/64 <= 7/32 <= 35/64` | 6.000000 | 2.192645 | 14 |
| cycle growth L6 | 11/32 | 512 | 212 | `1/512 <= 11/32 <= 53/128` | 9.000000 | 1.540568 | 176 |
| path full L6 | 639417/1254400000 | 250880 | 225 | `1/250880 <= 639417/1254400000 <= 45/50176` | 17.936638 | 10.937953 | 639417/5000 |
| cycle full L6 | 99899/88200000 | 490000 | 706 | `1/490000 <= 99899/88200000 <= 353/245000` | 18.902422 | 9.786093 | 99899/180 |
| path LB1 full L6 | 19/7560 | 20160 | 93 | `1/20160 <= 19/7560 <= 31/6720` | 14.299208 | 8.636243 | 152/3 |
| cycle LB1 full L6 | 37/6048 | 20160 | 364 | `1/20160 <= 37/6048 <= 13/720` | 14.299208 | 7.352789 | 370/3 |
| path priority growth L6 | 7/32 | 32 | 7 | `1/32 <= 7/32 <= 7/32` | 5.000000 | 2.192645 | 7 |
| cycle priority growth L6 | 11/32 | 32 | 14 | `1/32 <= 11/32 <= 7/16` | 5.000000 | 1.540568 | 11 |
| C13 early termination (normalized) | 1 | 2 | 2 | `1/2 <= 1 <= 1` | 1.000000 | 0.000000 | 2 |
| C14 restricted path6 budget5 (normalized) | 1 | 3 | 4 | `1/3 <= 1 <= 4/3` | 1.584963 | 0.000000 | 3 |

All exact sandwich inequalities hold under the normalized sequential definition.
The generated `selection_accounting` table includes the 20 baseline/local/
priority scenarios plus all five counterexample budgeted worlds (C10-C14);
C13 (`Q_UE=2/3`) and C14 (`Q_UE=1/2`) have `Q_UE<1`. For C13 the normalized
data give `p=1`, `b_min=2`, `N_G=2` and `N_eff=2`; the raw prefix branch product
is `3`, so the raw-product diagnostic is `p*B^seq_min=3>N_G=2`
(`raw_prefix_product_upper_bound_holds_exact=false`). For C14 the normalized
data give `p=1`, `b_min=3`, `N_G=4`, `N_eff=3` (`1/3 <= 1 <= 4/3`), while the
raw sequential prefix branch product minimum is `6`, so the raw diagnostic is
`p*6=6>N_G=4` (also flagged false). Thus the sandwich is a statement about the
normalized sequential law's word probabilities (equivalently
`b_min=Q_UE*min B^seq_UE`), not about raw prefix products when `Q_UE<1`; nor
is it a statement about the raw unrestricted weight `P^raw_UE` or the
normalized conditional unrestricted law `P^cond_UE` (which coincide with
`q^norm_UE` only under Theorem 1(4)).
If a resource budget excludes all goal histories (e.g. total budget `<5`), then
`p=0` and selection information is infinite: no endogenous scheduler can reach
the goal without changing the resource model. Local budget 1 raises `p`, hence
lowers `I_sel`, but minimal plan information `c` can remain much larger than
`I_sel`; there is no monotone "more constraint = more scheduler information"
principle (the hard B<5 cap gives infinity, while LB1 reduces it).

## 3. Ordinary-language theorem and counterexamples

*Prior audit correction (preserved in the record).* An earlier version of
Theorem 1 claimed that fixed-horizon `P_UE`, `P_US`, `P_UH` and `P_UC` over
feasible words are the unconstrained laws restricted to the feasible slice. The
claim is **false** for `P_UE` and `P_US`: sequential resource-feasible
selection re-normalises over the affordable enabled events/sites at each
prefix, which is not endpoint conditioning. **Counterexample 1/6 vs 1/5** below
refutes it exactly. `Round3Lean.lean` formalises only the narrower feasibility,
endpoint, cost and remaining-budget quotient core, not any selection-law
restriction.

*Follow-up audit correction (Theorem 1 part 4, preserved in the record).* A
later version of part 4 used one event-count ratio
`rho(w)=prod_t |E(s_t)|/|A(s_t,r_t)|` for both `P_UE` and `P_US`, identified the
raw unrestricted weight with the normalized conditional law, and claimed that
constant `rho` implies equality with the constant equal to `1/Z_R`. That is
**false** in three independent ways. (i) `P_US` has both site-count and
within-site branching: constant event-count `rho_UE` (and even constant
site-count `rho_site`) does not determine `rho_US`, because the within-site
factor `|E_{site}|/|A_{site}|` depends on the site chosen by the word.
**Counterexample site branching** below has constant `rho_UE=3/2` and
`rho_site=1`, yet budgeted `P_US` gives `(1/2,1/2)` on `{a,c}` while
conditioned unrestricted `P_US` gives `(1/3,2/3)`. (ii) The sequential per-word
products are a sub-probability with budgeted completion mass `Q_R<=1`, not
necessarily a normalized law. **Counterexample early termination** below has
constant `rho_UE=rho_US=2`, feasible-slice unrestricted mass `Z_R=1/3` (base
horizon mass `1`), budgeted completion mass `Q_R=2/3`, raw sequential weights
`(1/3,1/3)`, and conditioned weights `(1/2,1/2)`; normalizing by `Q_R` restores
`(1/2,1/2)`. (iii) The raw unrestricted weights and the normalized conditional
unrestricted law are distinct whenever `Z_R<1` (and raw sequential weights and
normalized sequential weights are distinct whenever `Q_R<1`); since Section 1.1
defines `P_UE` as a normalized conditional law, substituting that `P_UE` into
the raw identity `q_UE=P_UE*rho_UE` is invalid. **Counterexample C14 restricted
path6 horizon/budget 5** below has `Z_UE=Q_UE=1/2`, raw unrestricted
`P^raw_UE(w)=q_UE(w)=1/6`, normalized conditional `P^cond_UE(w)=1/3` and
`rho_UE=1`, so the mixed identity would instead assert `1/6=(1/3)*1`. The
corrected part 4 separates event/site/within-site factors, raw versus
normalized objects (`P^raw`, `P^cond`, `q`, `q/Q`), and the distinct masses
`Z` (feasible-slice unrestricted, reaches horizon within budget) and `Q`
(budgeted sequential completion); the earlier qualification **Counterexample
1/2 vs 1/2** remains true under the corrected condition (`rho_UE=rho_US=2`,
`Q_R=1`, `Z_R=1/2`, both laws `1/2` each).

### Theorem 1 (Additive resource accounting preserves feasibility and the feasible causal quotient; it does not restrict selection laws)

Let `W` be a finite local-event world with the state-indexed operational diamond
relation. Suppose a resource counter `r` (initial `R`) is updated by an
order-independent additive cost `c(e) >= 0` for each event `e`; an event is
affordable at `r` iff `r >= c(e)`, and firing it sends `(s,r)` to
`(delta(s,e), r - c(e))`. Then:

1. *(Diamond preservation needs the combined cost.)* Whenever two events `a,b`
   form an operational diamond at a state `s` without the counter, they form an
   operational diamond at `(s,r)` **iff** `c(a)+c(b) <= r`; both orders then end
   at the same organisation state and the same remaining counter
   `r - c(a) - c(b)`. The `if` direction is Lean `diamond_additive_resource`
   (which carries the combined-cost hypothesis); the `only if` direction is
   immediate because `ResourceStep` projects to the base step. Individual
   affordability `c(a),c(b) <= r` is not enough: with `c(a)=c(b)=2` and `r=3`,
   both are individually affordable but neither two-step order is legal.
2. *(Feasible slice and linearizations.)* A base-legal finite word `w` is
   resource-legal iff its total cost `C(w)` is at most `R`; every prefix is
   affordable because costs are nonnegative. Every base history `w'` in the same
   operational trace class as a feasible `w` has the same event multiset, hence
   the same total
   cost and endpoint, and remains legal with the same remaining budget
   `R-C(w)`. (Lean: `run_resource_of_run`, `additive_resource_quotient_sound`.)
3. *(Causal quotient on the feasible slice.)* Consequently the operational
   causal classes of resource-feasible words are exactly the trace classes of
   `W` lying in the feasible slice: every base-diamond swap inside a feasible
   word stays affordable at its prefix, and cost is trace-invariant, so each
   base trace class is wholly feasible or wholly infeasible. Fixed-horizon
   `P_UH` and `P_UC` over feasible words therefore equal the unrestricted `P_UH`
   and `P_UC` conditioned (re-normalised) on the feasible slice.
4. *(Qualification: `P_UE`/`P_US` are not restrictions; raw/normalized
   identities and exact condition.)* Fixed-horizon `P_UE` and `P_US` under
   sequential resource-feasible selection are **not** in general the
   unrestricted laws conditioned on the feasible slice. Let `H_L^R` be the
   resource-legal length-`L` words (equal to the feasible slice). For a base
   prefix state `s_t` write `E_t=E(s_t)` for the unrestricted enabled events and
   `A_t=A(s_t,r_t)` for the affordable enabled subset; write `S_t` and `S_A,t`
   for the corresponding enabled/affordable site sets, and `E_{e,t}` and
   `A_{e,t}` for the enabled/affordable events at the site of the symbol `e_t`
   of `w=e_0...e_{L-1}`. For `w in H_L^R` define:

   - *raw unrestricted per-word weights* (subprobability on the feasible slice)
     `P^raw_UE(w)=prod_t 1/|E_t|`,
     `P^raw_US(w)=prod_t 1/(|S_t|*|E_{e_t,t}|)`, with feasible-slice
     unrestricted masses `Z_UE=sum_{w in H_L^R} P^raw_UE(w)`,
     `Z_US=sum_{w in H_L^R} P^raw_US(w)` (each `<=1`). Here `Z_L` is the
     unrestricted raw mass on the feasible horizon-`L` slice `H_L^R`: the
     probability an unrestricted local-clock run reaches horizon `L` **and**
     stays within the declared resource budget at every prefix (reaches
     horizon within budget). It is **not** the bare probability of reaching
     horizon `L` and **not** the budgeted completion mass `Q_L` below.
     `Z_L=1` iff every unrestricted branch reaches horizon `L` and stays
     resource-feasible through `L` (no early dead-end and no within-horizon
     budget violation); in C10 the base world reaches `L=2` on every branch
     (horizon mass `1`) yet `Z_UE=5/6<1` because `1/6` raw mass violates the
     budget, while `Q_UE=1`;
   - *normalized conditional unrestricted laws* on the feasible slice
     `P^cond_UE(w)=P^raw_UE(w)/Z_UE`, `P^cond_US(w)=P^raw_US(w)/Z_US`
     (`Z_L>0`) — conditioning the unrestricted law on feasible-slice
     membership (within-budget horizon), not on budgeted sequential
     completion;
   - *raw sequential (budgeted) subprobability weights*
     `q_UE(w)=prod_t 1/|A_t|`,
     `q_US(w)=prod_t 1/(|S_A,t|*|A_{e_t,t}|)`, with budgeted completion masses
     `Q_UE=sum_w q_UE(w)`, `Q_US=sum_w q_US(w)` (`<=1`) — the probability
     budgeted local selection takes all `L` steps without early termination;
   - *normalized sequential fixed-horizon laws* `q^norm_UE(w)=q_UE(w)/Q_UE`,
     `q^norm_US(w)=q_US(w)/Q_US` (`Q_L>0`);
   - *ratio products* `rho_UE(w)=prod_t |E_t|/|A_t|`
     (`=q_UE(w)/P^raw_UE(w)`), `rho_site(w)=prod_t |S_t|/|S_A,t|`,
     `rho_within(w)=prod_t |E_{e_t,t}|/|A_{e_t,t}|`,
     `rho_US(w)=rho_site(w)*rho_within(w)` (`=q_US(w)/P^raw_US(w)`).

   `Z_L` and `Q_L` are masses of different laws over the same feasible slice
   `H_L^R`: `Z_L` weights words by unrestricted prefix counts `|E_t|`/`|S_t|`
   and corresponds to the event "reaches horizon `L` within budget", whereas
   `Q_L` weights words by affordable counts `|A_t|`/`|S_A,t|` and corresponds
   to the event "budgeted sequential selection completes all `L` steps without
   early termination". They need not be equal: C10 `Z=5/6,Q=1`; C11 `Z=1/2,
   Q=1`; C12 `Z_UE=2/3,Z_US=3/4,Q=1`; C13 `Z=1/3,Q=2/3`; C14 `Z=Q=1/2` (there
   the budget never binds and both laws lose the same dead-end mass, while the
   base horizon mass is also `1/2`).

   Then for every feasible `w`:

   - *(Raw identity.)* `q_UE(w)=P^raw_UE(w)*rho_UE(w)` and
     `q_US(w)=P^raw_US(w)*rho_US(w)`.
   - *(Normalized identity.)* For `L=UE,US` with `Q_L>0` and `Z_L>0`,
     `q^norm_L(w)=P^cond_L(w)*rho_L(w)*(Z_L/Q_L)`; equivalently
     `q_L(w)/Q_L=(P^raw_L(w)/Z_L)*rho_L(w)*(Z_L/Q_L)=P^raw_L(w)*rho_L(w)/Q_L`,
     hence `q^norm_L(w)/P^cond_L(w)=rho_L(w)*Z_L/Q_L`.

   Consequently:

   (a) *(Raw sequential equals conditioned unrestricted.)* `q_L(w)=P^cond_L(w)`
   for every feasible `w` **iff** `rho_L(w)=1/Z_L` identically on `H_L^R`.
   Because `Q_L=sum_w q_L(w)`, this implies `Q_L=1`; equivalently raw
   sequential equality with the conditioned law holds iff the relevant `rho_L`
   is constant and `Q_L=1` (the constant is then `1/Z_L`). Raw sequential
   equality with the raw unrestricted weight, `q_L(w)=P^raw_L(w)`, holds iff
   `rho_L(w)=1` identically (then `Q_L=Z_L`, not necessarily `1`).

   (b) *(Normalized sequential equals conditioned unrestricted.)* When `Q_L>0`
   and `Z_L>0`, `q_L(w)/Q_L=P^cond_L(w)` for every feasible `w` **iff**
   `rho_L(w)` is constant over `H_L^R`. The constant is then `Q_L/Z_L` (equal
   to `1/Z_L` only when `Q_L=1`, and equal to `1` when `Q_L=Z_L`), and
   `Q_L=rho_L Z_L`.

   The conditions are separate for `L=UE` and `L=US`: `rho_UE` is the
   event-count product, while `rho_US` additionally contains the site-count and
   within-site factors. A constant `rho_UE` or constant `rho_site` does **not**
   imply constant `rho_US`, because `rho_within` depends on the site chosen by
   the word. An affordable-set change (`A(s,r)` strictly contained in `E(s)` at
   some prefix) makes the affected factors `>1`, but neither constancy nor
   equality follows automatically. Five exact witnesses delimit the statement
   (in the bullets below, `P_UE`/`P_US` denote the normalized sequential
   fixed-horizon laws unless superscripted; raw objects are written with
   `^raw` or `q`):

   - **C10 (1/6 vs 1/5):** `Q_UE=Q_US=1`, `Z_UE=Z_US=5/6`,
     `rho_UE=rho_US` nonconstant (`1` on cheap-first feasible words, `3/2` on
     expensive-first); normalized sequential goal probabilities
     `P_UE=P_US=1/6 != 1/5` conditioned (`P_UH=P_UC=1/5`).
   - **C11 (1/2 vs 1/2):** `Q_UE=Q_US=1`, `Z_UE=Z_US=1/2`,
     `rho_UE=rho_US=2` constant; raw and normalized sequential laws both assign
     `1/2` to `ac,bc`, matching conditioned; an affordable-set change is not
     sufficient for a discrepancy.
   - **C12 (site branching):** `Q=1`, `Z_UE=2/3`, `Z_US=3/4`, `rho_UE=3/2`
     constant and `rho_site=1` constant, but `rho_within` is `2` on `a` and `1`
     on `c`, so `rho_US` is `2` vs `1`; budgeted `P_US` gives `(1/2,1/2)` to
     `{a,c}` while conditioned gives `(1/3,2/3)`, whereas `P_UE` agrees at
     `(1/2,1/2)`.
   - **C13 (early termination):** `Q_UE=Q_US=2/3<1`, `Z_UE=Z_US=1/3`,
     `rho_UE=rho_site=rho_US=2` constant (so `rho=Q/Z`, not `1/Z=3`); raw
     sequential weights `(1/3,1/3)` differ from conditioned `(1/2,1/2)`, while
     normalized sequential weights `(1/2,1/2)` match conditioned; `c` first
     leaves budget `0` and terminates at length `1` with mass `1/3`. For
     `w=ab`, the raw identity is `q_UE=1/3=P^raw_UE*rho_UE=(1/6)*2` and the
     normalized identity is
     `q^norm_UE=1/2=P^cond_UE*rho_UE*(Z/Q)=(1/2)*2*(1/2)`.
   - **C14 (restricted path6 horizon/budget 5):** restrict the path6
     growth-only world to the declared action subset
     `{catalyze_3, grow_0, grow_2, nucleate_1, role_2, role_4}` at horizon `5`
     with unit additive budget `5`; the unrestricted reference is the same
     restricted action-subset world without the budget. The restricted world
     has four legal length-5 goal words; dead-end prefixes
     (`nucleate_1,grow_0,grow_2` and `nucleate_1,grow_2,grow_0`) carry mass
     `1/2`, so `Z_UE=Z_US=1/2`. Unit
     budget `5` never binds before horizon `5`, so `A_t=E_t` on every feasible
     prefix, `Q_UE=Q_US=1/2`, and `rho_UE=rho_site=rho_within=rho_US=1` on
     every feasible word. Raw UE weights are the multiset
     `{1/6,1/6,1/12,1/12}`, normalized sequential and conditioned weights
     `{1/3,1/3,1/6,1/6}`, and raw US weights `{1/4,1/8,1/16,1/16}` with
     normalized/conditioned US `{1/2,1/4,1/8,1/8}`. For a raw-`1/6` UE word `w`,
     the named identities read
     `q_UE=1/6=P^raw_UE*rho_UE=(1/6)*1` and
     `q^norm_UE=1/3=P^cond_UE*rho_UE*(Z_UE/Q_UE)=(1/3)*1*(1/2)/(1/2)`; reading
     `P` as the normalized conditional value `1/3` in the raw identity would
     instead give the false `1/6=(1/3)*1`. Constant `rho=1=Q/Z` makes
     normalized sequential equal conditioned even though `Q=Z=1/2<1`; raw
     sequential differs from conditioned because `Z<1` (not because `Q<1`).
     Raw and normalized identities hold for every feasible word (exact data:
     `data/e3_results.json` `restricted_path6_budget5_counterexample`;
     independently checked by `check_e3.py` and `test_e3.py`).

   In particular, the identities are stated between matching conventions
   (`q_L` with `P^raw_L`, or `q_L/Q_L` with `P^cond_L`); mixing `P^cond` into
   the raw identity is invalid whenever `Z_L/Q_L != 1` or `Z_L != 1`.

   No Lean theorem asserts selection-law restriction; Round-3 `Round3Lean.lean`
   proves only the narrower feasibility/endpoint/cost/remaining-budget quotient
   statement of parts 1-2 (plus witnesses and boundaries).

*Proof in ordinary language.* (1) Resource executability of both orders is
base executability plus affordability of `c(a)+c(b)` at each step; both orders
subtract the same sum. (2) Nonnegative costs make every prefix cost at most the
total cost; adjacent diamond swaps preserve the event multiset, so they preserve
total cost, endpoint and remaining budget; `run_resource_of_run` executes the
word from `(s,R)` with remaining budget `R-C(w)`. (3) A base diamond at a prefix
state of a feasible word has combined cost at most the remaining budget, so it
remains a resource diamond; conversely every resource diamond is a base diamond.
Trace invariance of cost partitions base trace classes into wholly feasible and
wholly infeasible classes. (4) Both `q` and `P^raw` factor over prefixes. For
UE, `q_UE(w)/P^raw_UE(w)=rho_UE(w)`; for US,
`q_US(w)/P^raw_US(w)=rho_site(w)*rho_within(w)=rho_US(w)`, giving the raw
identities. Dividing by `Q_L` and writing `P^cond_L=P^raw_L/Z_L` gives
`q^norm_L(w)=q_L(w)/Q_L=(P^raw_L(w)*rho_L(w))/Q_L
=P^cond_L(w)*rho_L(w)*(Z_L/Q_L)`, the normalized identity. Summing over
`H_L^R` gives `Q_L=sum_w P^raw_L(w)*rho_L(w)` and
`Q_L=sum_w P^cond_L(w)*rho_L(w)*Z_L`. Raw equality `q_L(w)=P^cond_L(w)` on
every feasible word is equivalent to `rho_L=1/Z_L`; summing then forces
`Q_L=1`. Raw equality `q_L(w)=P^raw_L(w)` is equivalent to `rho_L=1` (so
`Q_L=Z_L`). Normalized equality `q_L(w)/Q_L=P^cond_L(w)` is equivalent to
`rho_L/Q_L=1/Z_L`, i.e. `rho_L` constant with value `Q_L/Z_L`; summing that
constant times `P^cond_L` or `P^raw_L` gives `Q_L` automatically. Constant
`rho_UE` only controls the event-uniform law; `P_US` needs the separate site
and within-site products `rho_site` and `rho_within`. Early termination is
exactly `Q_L<1`: **C13** shows constant `rho` with `Q<1` leaves raw sequential
weights unequal to conditioned while normalized weights agree; **C14** shows
that even with `rho=1` and `Q=Z=1/2` the raw unrestricted weight `1/6` differs
from the conditional `1/3`, so the named conventions must not be mixed. QED.

*Boundary.* The theorem needs order-independent additive accounting. If the
resource update depends on order (`a:r:=r+1`, `b:r:=2r`) both orders can remain
legal but end in different resource states, so the class splits (two-site
counterexample above). If a resource serialises access, classes collapse
(Theorem 2). Exact path6/cycle6 checks at unit cost with budget equal to horizon
(global budget 5/6) preserve partition digests and `P_UC` because no fixed-length
word is excluded; they do not test heterogeneous-cost restriction of
`P_UE`/`P_US`, which **C10** refutes. **C11** shows an affordable-set change
need not change the conditioned law; **C12** shows even constant event-count
and site-count ratios do not determine `P_US` because the within-site factor is
site-dependent; **C13** shows constant `rho` with early-termination mass `Q<1`
separates raw from normalized sequential equality; **C14** shows the raw
unrestricted/normalized conditional distinction with `Z=Q=1/2`, `rho=1`, raw
UE `1/6` vs normalized `1/3`. The exact identities and conditions are
Theorem 1(4)(a)-(b).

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

### Theorem 3 (Normalized fixed-horizon selection-information sandwich)

For any finite resource-constrained world at fixed horizon `L`, let `H_L^R` be
the set of legal length-`L` words, `q_UE(w)=prod_t 1/|A(s_t,r_t)|` the raw
sequential UE subprobability weights, `Q_UE=sum_{w in H_L^R} q_UE(w)>0` the
budgeted completion mass, and `q^norm_UE(w)=q_UE(w)/Q_UE` the normalized sequential
fixed-horizon law on `H_L^R` (this is the `P_UE` column of the tables). For
`w in H_L^R` define
`I^norm_UE(w)=-log2 q^norm_UE(w)=log2(Q_UE*B^seq_UE(w))`, where
`B^seq_UE(w)=prod_t |A(s_t,r_t)|` is the sequential prefix branch product. Let
`G_R` be the goal subset of `H_L^R`, `N_G=|G_R|`, and `p=q^norm_UE(G_R)`. If
`p>0`, define
`b_min=min_{w in G_R} 2^{I^norm_UE(w)}=min_{w in G_R} 1/q^norm_UE(w)
=Q_UE*min_{w in G_R} B^seq_UE(w)`. Then any scheduler distribution `Q` on
`H_L^R` with `Q(G_R)=1` has `D_KL(Q||q^norm_UE) >= log2(1/p)`, and
`log2(1/p) <= c <= log2(1/p)+log2 N_G`, where
`c=min_{w in G_R} I^norm_UE(w)=log2 b_min`; exact certificate
`1 <= p*b_min <= N_G` with `N_eff=p*b_min`. If `G_R` is empty, `p=0`, the
lower bound is infinite, and no admissible scheduler succeeds without changing
the resource model.

*Raw-product scope boundary.* When `Q_UE=1`, `q^norm_UE=q_UE` and
`b_min=min_{w in G_R} B^seq_UE(w)`, so the theorem reduces to the Round-1 raw
branch-product certificate. When `Q_UE<1`, `I^norm_UE(w)=log2 Q_UE +
log2 B^seq_UE(w)` differs from the raw prefix `log2 B^seq_UE(w)` by
`log2 Q_UE<0`; substituting raw `B^seq_min` for `b_min` can violate the upper
bound. C13 and C14 are exact witnesses: for C13, `Q_UE=2/3`,
`B^seq_UE(ab)=B^seq_UE(ba)=3`, normalized `q^norm_UE(ab)=q^norm_UE(ba)=1/2`,
so `p=1`, `b_min=2`, `N_G=2` and `1<=p*b_min=2<=2`, while raw `B^seq_min=3`
gives `p*3=3>2`; for C14, `Q_UE=1/2`, `B^seq_min=6`, `q^norm_UE` has maximum
`1/3`, so `p=1`, `b_min=3`, `N_G=4` and `1<=p*b_min=3<=4`, while raw
`B^seq_min=6` gives `p*6=6>4`. The implementation reports both quantities and
flags the raw-product bound (`raw_prefix_product_upper_bound_holds_exact`).
Note also that `B^seq_UE` is the *sequential* branch product `prod |A|`, not the
unrestricted `B^raw_UE=prod |E|`; Theorem 3 concerns `q^norm_UE`, not `P^raw_UE`.

*Proof.* Conditioning on `G_R` gives the KL lower bound. Since
`p = sum_{w in G_R} q^norm_UE(w) = sum_{w in G_R} 2^{-I^norm_UE(w)}` and
`c = min_{w in G_R} I^norm_UE(w)`, every goal word has
`2^{-I^norm_UE(w)} <= 2^{-c}` while the minimising word contributes `2^{-c}`;
hence `2^{-c} <= p <= N_G 2^{-c}`, equivalently `1 <= p*b_min <= N_G` with
`b_min = 2^c = min_{w in G_R} 1/q^norm_UE(w)=Q_UE*min_{w in G_R} B^seq_UE(w)`.
Taking `log2` gives `log2(1/p) <= c <= log2(1/p)+log2 N_G`. For the reproduced
path growth L6 values (`p=7/32`, `Q_UE=1`, `b_min=64`, `N_G=35`) this reads
`1/64 <= 7/32 <= 35/64`. This is the finite Round-1 selection bound applied
to the normalized sequential resource-restricted history law; no novelty is
claimed for the KL identity.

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
- **C10 — Counterexample 1/6 vs 1/5: "An additive budget preserves fixed-horizon
  scheduling laws by restriction."** False. Take four independent one-shot
  events `a,b,c,d` on four sites with additive costs `1,1,2,2`, initial budget
  `R=3`, horizon `L=2`, target = both cheap sites `a,b` active. Under sequential
  budgeted selection (`q^norm_UE`, equal to the raw `q_UE` here because
  `Q=1`; `q^norm_US` coincides for the same reason and each site has one
  event), the first event is uniform over all four: with probability `1/2` a
  cheap event fires, leaving budget `2` and all three remaining events
  affordable, so the second cheap event has probability `1/3`; hence the target
  probability is `1/2 * 1/3 = 1/6`. If an expensive event fires first, remaining
  budget `1` leaves only the two cheap events affordable, so the target is
  unreachable. In the unrestricted base world the raw `P^raw_UE` weights give
  `4*3=12` equally likely ordered pairs (each `1/12`; the base horizon mass is
  `1` because every unrestricted branch reaches `L=2`); the feasible slice of
  total cost at most `3` has `10` words (only the two expensive-expensive
  orders are excluded), of which `2` are the cheap-cheap orders, so the
  feasible-slice unrestricted mass is `Z_UE=5/6<1` (the excluded `1/6` raw
  mass violates the budget) while budgeted selection can complete two steps on
  every budgeted branch, giving completion mass `Q_UE=1`. Conditioning the
  unrestricted law on that slice (`P^cond_UE`) gives `2/10 = 1/5`. The raw
  weights already differ per feasible word: cheap-first feasible words have
  budgeted `q_UE=1/12`, expensive-first feasible words have `1/8`
  (`1/4 * 1/2`), whereas the normalized conditional unrestricted law gives
  every feasible word `1/10`. Thus **Counterexample 1/6 vs 1/5**: budgeted
  `P_UE=1/6` is not equal to `1/5` (conditioned unrestricted `P^cond_UE`;
  identically for `P_US`), while budgeted `P_UH = P_UC = 1/5` equals the
  conditioned unrestricted values, confirming the narrower Theorem 1(3). Here
  `Q_UE=Q_US=1`, `Z_UE=Z_US=5/6` and `rho_UE=rho_US` is `1` on cheap-first
  feasible words and `3/2` on expensive-first (both nonconstant), so raw and
  normalized sequential laws both differ from conditioned (Theorem 1(4)(a)-(b)).
  Exact data: `data/e3_results.json`
  `additive_budget_law_restriction_counterexample`; independently checked by
  `check_e3.py` (including literal word and class enumeration) and `test_e3.py`.
- **C11 — Counterexample 1/2 vs 1/2: "A change in the affordable set necessarily
  changes the conditioned scheduling law."** False. Four actions
  `a,b,c,d`: root actions `a,b` write the same readiness site `0` and are
  mutually exclusive (`a:0->1`, `b:0->2`, enabled only at `0`); continuations
  `c` (site 1) and `d` (site 2) are both enabled after either root action.
  Costs `a=b=c=1`, `d=2`, initial budget `R=2`, horizon `L=2`. At the root only
  `a,b` are enabled, so each has probability `1/2`. After either `a` or `b`
  the unrestricted enabled set is `{c,d}`, but remaining budget `1` removes the
  continuation `d` from each branch, leaving only `c` affordable. Thus the
  affordable set changes on every branch. Unrestricted horizon-2 words are
  `ac,ad,bc,bd` with raw `P^raw_UE=P^raw_US=1/4` each (base horizon mass `1`,
  since the unrestricted base reaches `L=2` on every branch). Sequential
  budgeted `q_UE=q_US=q^norm_UE=q^norm_US` assigns `1/2` to each of the two
  remaining words `ac,bc` (budgeted completion mass `Q=1`). The feasible slice
  (total cost `<=2`) is exactly `{ac,bc}`, with feasible-slice unrestricted
  mass `Z_R=1/2`; conditioning the unrestricted law
  on that slice gives `(1/4)/(1/2)=1/2` to each word. Hence both laws assign
  probability `1/2` each to the remaining words despite the affordable-set
  change (`TV=0`). Under the corrected condition, `Q_UE=Q_US=1`,
  `Z_UE=Z_US=1/2`, `rho_UE=rho_US=2` (with `rho_site=2`, `rho_within=1`), so
  `rho=1/Z=2` and raw as well as normalized sequential weights both coincide
  with conditioned; e.g. the raw identity is
  `q_UE(ac)=1/2=P^raw_UE(ac)*rho_UE=(1/4)*2`. Contrast C10 (nonconstant
  `rho` `1` vs `3/2`, `Q=1`, differs), C12 (constant `rho_UE=3/2` and
  `rho_site=1` but nonconstant `rho_US=2` vs `1`, so `P_US` differs), and C13
  (constant `rho=2` but `Q=2/3<1`, so raw weights differ while normalized
  weights agree). Exact data: `data/e3_results.json`
  `affordable_set_change_law_equality_counterexample`; independently checked by
  `check_e3.py` (budgeted DP plus literal word enumeration) and `test_e3.py`.
- **C12 — Counterexample site branching (within-site selection matters):
  "Constant event-count and site-count ratios determine `P_US`."** False. Let
  site `0` have events `a` (cost `1`) and `b` (cost `2`), mutually exclusive
  (`a:0->1`, `b:0->2`, enabled only at site 0 value `0`), and let site `1` have
  one event `c` (cost `1`, `c:0->1`). Initial state `(0,0)`, budget `R=1`,
  horizon `L=1`, goal = `a` fired. Unrestricted `E={a,b,c}` gives raw
  `P^raw_UE` weights `1/3` each; enabled sites are `{0,1}` with site 0 holding
  two events and site 1 one, so raw `P^raw_US` weights are
  `a=1/4, b=1/4, c=1/2` (base horizon mass `1`, since all three length-1
  branches reach the horizon). The feasible slice `{a,c}` has `Z_UE=2/3` and
  `Z_US=3/4`, giving normalized conditional weights `P^cond_UE` `(1/2,1/2)`
  and `P^cond_US` `(1/3,2/3)`. Budgeted `A={a,c}` on sites `{0,1}` has raw
  sequential weights `q_UE=(1/2,1/2)` and `q_US=(1/2,1/2)` with budgeted
  completion mass `Q=1` (so the normalized sequential weights coincide with
  them; `Q=1` while `Z_UE=2/3, Z_US=3/4`). At the single prefix
  `rho_UE=|E|/|A|=3/2` constant and `rho_site=|S|/|S_A|=1` constant, but
  `rho_within(a)=|E_0|/|A_0|=2/1=2` while `rho_within(c)=1/1=1`; hence
  `rho_US` is `2` on `a` and `1` on `c`, and
  `q_US(w)=P^raw_US(w)*rho_US(w)` gives `(1/2,1/2)` vs conditioned
  `(1/3,2/3)`. `q^norm_UE` agrees at `(1/2,1/2)` because
  `rho_UE=3/2=1/Z_UE` is constant with `Q=1`. Thus a constant event-count or
  site-count ratio is not enough for `P_US`; the within-site factor is
  load-bearing (TV(P_US)=1/6). Exact data: `data/e3_results.json`
  `site_branching_law_ratio_counterexample`; independently checked by
  `check_e3.py` (literal words plus direct ratio recomputation) and
  `test_e3.py`.
- **C13 — Counterexample early termination: "Constant `rho` suffices for raw
  sequential equality, and its value is `1/Z_R`."** False. Take three
  independent one-shot events `a,b` (cost `1` each) and `c` (cost `2`) on
  sites `0,1,2`, initial `(0,0,0)`, budget `R=2`, horizon `L=2`, goal = both
  cheap sites `a,b` active. Unrestricted length-2 words are the six ordered
  pairs of distinct events, each with raw `P^raw_UE=P^raw_US=1/6` (the base
  world reaches `L=2` on every branch, so its horizon mass is `1`); the
  feasible slice `{ab,ba}` has feasible-slice mass `Z_UE=Z_US=1/3` and
  normalized conditional weights `(1/2,1/2)`. In the budgeted world all three
  events are initially
  affordable; after `a` (or `b`), remaining budget `1` leaves `E={b,c}` but
  `A={b}` (or `{a}`), so raw sequential weights are `q(ab)=q(ba)=1/3`. If `c`
  fires first, budget is `0` while `a,b` remain enabled but unaffordable, so
  the sequential process terminates at length `1` with mass `1/3`; completion
  mass `Q_UE=Q_US=2/3<1`. On `{ab,ba}` the ratios are
  `rho_UE=rho_site=rho_US=2` constant (`rho_within=1`), but `1/Z=3`, and the
  constant equals `Q/Z=(2/3)/(1/3)=2`. Raw sequential weights `(1/3,1/3)`
  differ from conditioned `(1/2,1/2)`; normalizing `q/Q` gives `(1/2,1/2)`,
  which equals conditioned. For `w=ab`, the raw identity reads
  `q_UE=1/3=P^raw_UE*rho_UE=(1/6)*2` and the normalized identity reads
  `q^norm_UE=1/2=P^cond_UE*rho_UE*(Z/Q)=(1/2)*2*(1/2)`. Thus constant `rho`
  does not give raw sequential equality with conditioned unless `Q=1` (and
  `Z`-normalized equality unless `Q=1`), and the constant is `Q/Z`, not
  `1/Z`; a fixed-horizon sequential law must state whether it is normalized
  by `Q`. For the normalized selection sandwich, `p=q^norm_UE(G)=1`,
  `b_min=min 1/q^norm_UE(w)=2` and `N_G=2`, so `1<=p*b_min=2<=2` holds; the
  raw sequential prefix branch-product min is `3` and `p*3=3>2`, showing
  exactly why Theorem 3 uses normalized `I^norm_UE(w)` and
  `b_min=Q_UE*B^seq_min`. Exact data:
  `data/e3_results.json` `early_termination_mass_counterexample`;
  independently checked by `check_e3.py` (literal words, ratio recomputation and
  terminal-prefix check) and `test_e3.py`.
- **C14 — Counterexample restricted path6 horizon/budget 5: raw unrestricted
  `1/6`, normalized/conditioned `1/3`, `Q=Z=1/2`, `rho=1`.** The mixed reading
  `q_raw=P^cond*rho` of the Theorem 1(4) identity is false even when the budget
  never binds: the raw unrestricted weight and the normalized conditional law
  differ whenever `Z<1`. Restrict the path6 growth-only world to
  `{catalyze_3, grow_0, grow_2, nucleate_1, role_2, role_4}` at horizon `L=5`
  with unit additive costs and budget `5`; the unrestricted reference is the
  same restricted action-subset world without the budget. The restricted
  world has four legal
  length-5 words, all goal words, with raw `P^raw_UE` weights
  `{1/6,1/6,1/12,1/12}` (and `Z_UE=1/2`) and raw `P^raw_US` weights
  `{1/4,1/8,1/16,1/16}` (`Z_US=1/2`). Two prefixes that reach
  `(2,2,2,0,0,0)` — `nucleate_1,grow_0,grow_2` (raw UE mass `1/6`) and
  `nucleate_1,grow_2,grow_0` (raw UE mass `1/3`) — have no enabled event in the
  restricted action subset, so the unrestricted base itself has horizon mass
  `1/2` (not `1`), and the sequential process terminates before the horizon
  with total mass `1/2`; the unit budget `5` is never exhausted before
  horizon `5` (the budget does not bind). Hence the feasible-slice unrestricted
  mass is also `Z_UE=Z_US=1/2`, `Q_UE=Q_US=1/2` and `A_t=E_t` on
  every feasible prefix, `rho_UE=rho_site=rho_within=rho_US=1` on every
  feasible word, `q_UE=P^raw_UE` and `q_US=P^raw_US`. The normalized
  sequential and conditioned weights are `{1/3,1/3,1/6,1/6}` for UE and
  `{1/2,1/4,1/8,1/8}` for US. For the raw-`1/6` UE word `w`, the named raw
  identity is `q_UE=1/6=P^raw_UE*rho_UE=(1/6)*1` and the named normalized
  identity is
  `q^norm_UE=1/3=P^cond_UE*rho_UE*(Z_UE/Q_UE)=(1/3)*1*(1/2)/(1/2)`; reading
  `P` as the normalized conditional value `1/3` in `q=P*rho` would give the
  false `1/6=(1/3)*1`. Constant `rho=1=Q/Z` makes normalized sequential equal
  conditioned even though `Q=Z=1/2<1`; raw sequential differs from conditioned
  because `Z<1` (not because `Q<1`). In the selection sandwich row,
  `p=q^norm_UE(G)=1`, `b_min=3`, `N_G=4`, `N_eff=3`, while the raw sequential
  prefix branch-product min is `6` and `p*6=6>4` (flagged false). Exact data:
  `data/e3_results.json` `restricted_path6_budget5_counterexample`;
  independently checked by `check_e3.py` (literal words, DP, dead-end prefix
  enumeration, ratio recomputation, both named identities) and `test_e3.py`.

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
python3 run_study.py        # ~110 s; writes data/e3_results.json (~770 KB)
python3 check_e3.py         # independent DP + literal swap-closure checks: 818 passed, 0 errors
python3 -m pytest -q test_e3.py   # 17 passed
```

`check_e3.py` recomputes fixed-horizon normalized sequential laws
`q^norm_UE=q_UE/Q_UE` and `q^norm_US=q_US/Q_US` (and raw masses in `*_raw`
fields) by state-distribution dynamic programming (not word enumeration),
recomputes operational class counts by literal swap closure on the growth and
local-budget worlds, verifies exact rational identities, refinement,
global-budget invariance and negative-case witnesses, independently recomputes
**Counterexample 1/6 vs 1/5** (budgeted DP and literal word/class enumeration,
checking `1/6` vs `1/5` and the `P_UH`/`P_UC` restrictions at `1/5`),
**Counterexample 1/2 vs 1/2** (budgeted DP plus literal word enumeration,
checking the affordable-set branch removal and the exact `1/2` vs `1/2` word
laws), **Counterexample site branching** (literal words and direct
`rho_UE/rho_site/rho_within/rho_US` recomputation, checking `P_UE` agreement
and `P_US` `1/2,1/2` vs conditioned `1/3,2/3`), **Counterexample early
termination** (literal words, ratio recomputation, terminal-prefix check,
checking `Q=2/3`, raw weights `1/3` vs conditioned `1/2`, normalized `1/2`;
normalized DP `P_UE_goal=P_US_goal=1`, `P_UE_goal_raw=P_US_goal_raw=2/3`,
`Q_UE=Q_US=2/3`; selection accounting normalized `p=1`, `b_min=2`,
`N_eff=2<=N_G=2` while raw prefix product `p*3=3>N_G` is flagged false), and
**Counterexample C14 restricted path6 horizon/budget 5** (literal four-word
enumeration, DP summary, dead-end prefix enumeration with masses `1/6,1/3`
total `1/2`, direct `rho=1` recomputation, raw identity `q_raw=P^raw*rho` and
normalized identity `q_norm=P^cond*rho*(Z/Q)` on every feasible word, raw UE
`1/6` vs normalized/conditioned `1/3`, `Q=Z=1/2`, selection accounting
normalized `p=1`, `b_min=3`, `N_eff=3<=N_G=4` while raw prefix product
`p*6=6>N_G` is flagged false), and scans for undocumented floats, plus checks
that the mixed identity `q_raw=P^cond*rho` fails for C13/C14. It additionally
verifies from executable worlds/functions the distinction between reaching the
horizon and reaching the horizon within budget: C10 base raw horizon mass `1`
(reaches `L=2` on every branch) vs feasible-slice `Z_UE=5/6` and budgeted
completion `Q_UE=1`; C11 `1` vs `Z=1/2,Q=1`; C12 `1` vs `Z_UE=2/3,Z_US=3/4,
Q=1`; C13 `1` vs `Z=1/3,Q=2/3`; C14 control base horizon mass `Z=Q=1/2` (dead
ends, budget non-binding), checking the recorded
`horizon_vs_feasible_mass_distinction` witness block against recomputation.
The DP drops early-terminating mass and divides by budgeted completion mass
`Q` exactly as the word enumeration does, so normalized fixed-horizon
comparisons agree in all cases including C13 and C14.
`data/e3_results.json` is the single generated data artifact and includes a
`law_conventions` block and the compact
`horizon_vs_feasible_mass_distinction` witness block; all leaves are exact
integers/strings except `*_bits_approx` and `runtime_seconds_approx`.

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
- The selection-information sandwich is a finite corollary of Round-1 Theorem 1
  stated for the normalized sequential fixed-horizon law
  `q^norm_UE(w)=q_UE(w)/Q_UE` (reported as `P_UE` in the tables) with
  `I^norm_UE(w)=-log2 q^norm_UE(w)=log2(Q_UE*B^seq_UE(w))` and
  `b_min=Q_UE*min B^seq_UE(w)`; using raw sequential prefix branch products
  when `Q_UE<1` fails (C13: `p*B^seq_min=3>2`; C14: `p*6=6>4`) and is reported
  as a separate false diagnostic. The sandwich is not a statement about raw
  unrestricted `P^raw_UE` or conditioned unrestricted `P^cond_UE` except where
  the named identities of Theorem 1(4) make them equal to `q^norm_UE`. No
  novelty is claimed for the KL identity, trace theory, diamond semantics,
  abelian networks or energy games. No Round-2 Lean formalization was produced
  (the task requested an ordinary-language theorem/counterexample and no audit
  loop). Round-3 `experiments/spontaneous_organization/round3/lean/Round3Lean.lean`
  formalises only the narrower feasibility/endpoint/cost/remaining-budget
  quotient core (`additive_resource_quotient_sound`,
  `diamond_additive_resource`), not selection-law restriction; the latter is
  refuted by **Counterexample 1/6 vs 1/5**.
- Additive-budget preservation is a statement about feasible support, endpoints,
  remaining budgets and the operational trace quotient, not about scheduler
  probabilities: sequential laws need not equal the conditioned unrestricted
  laws under heterogeneous costs. Named conventions (Theorem 1(4)): raw
  unrestricted per-word weights `P^raw_UE(w)=prod_t 1/|E_t|`,
  `P^raw_US(w)=prod_t 1/(|S_t|*|E_{e_t,t}|)` with feasible-slice masses
  `Z_UE`, `Z_US` on `H_L^R` (`Z_L` = probability an unrestricted local-clock
  run reaches horizon `L` within budget at every prefix, not the bare
  horizon-reaching probability and not `Q_L`; `Z_L=1` iff every unrestricted
  branch reaches horizon `L` and stays resource-feasible through `L`);
  normalized conditional unrestricted laws `P^cond=P^raw/Z` (conditioning on
  within-budget horizon membership); raw sequential subprobability weights
  `q_UE(w)=prod_t 1/|A_t|`, `q_US(w)=prod_t 1/(|S_A_t|*|A_{e_t,t}|)` with
  budgeted completion masses `Q_UE`, `Q_US` (probability budgeted selection
  takes all `L` steps without early termination; `Z_L` and `Q_L` need not
  agree: C10 `Z=5/6,Q=1`; C13 `Z=1/3,Q=2/3`; C14 `Z=Q=1/2`); normalized
  sequential laws `q^norm=q/Q`. Ratio products:
  `rho_UE(w)=prod_t |E_t|/|A_t|`, `rho_site=prod_t |S_t|/|S_A_t|`,
  `rho_within=prod_t |E_{e_t,t}|/|A_{e_t,t}|`, `rho_US=rho_site*rho_within`.
  Exact identities: `q_L(w)=P^raw_L(w)*rho_L(w)` and
  `q^norm_L(w)=P^cond_L(w)*rho_L(w)*(Z_L/Q_L)`. Raw sequential equals
  conditioned unrestricted (`q_L=P^cond_L`) iff `rho_L=1/Z_L` on the feasible
  slice (hence `Q_L=1`); raw sequential equals raw unrestricted (`q_L=P^raw_L`)
  iff `rho_L=1` (then `Q_L=Z_L`); normalized sequential equals conditioned
  unrestricted iff `rho_L` is constant (constant `Q_L/Z_L`). `P_UE`/`P_US` differ
  from conditioned when `rho` is nonconstant with `Q=1` (**Counterexample 1/6 vs
  1/5**, `rho=1` vs `3/2`); an affordable-set change alone is not sufficient
  (**Counterexample 1/2 vs 1/2**, `rho=2`, `Q=1`, both laws `1/2` each);
  constant `rho_UE=3/2` and `rho_site=1` do not determine `P_US`
  (**Counterexample site branching**, `rho_US=2` vs `1`, `P_US` `1/2,1/2` vs
  `1/3,2/3`); constant `rho=2` with early termination `Q=2/3<1`
  (**Counterexample early termination**) makes raw weights `1/3,1/3` differ from
  conditioned `1/2,1/2` while normalized weights agree; and `Q=Z=1/2` with
  `rho=1` (**Counterexample C14 restricted path6 horizon/budget 5**) separates
  raw unrestricted UE `1/6` from normalized conditional `1/3`, so the mixed
  reading `q=P^cond*rho` fails (`1/6 != 1/3`) while both named identities hold.
  Only `P_UH`/`P_UC` coincide with conditioned restrictions in general.
  Unit-cost `budget = horizon` calibration equalities do not generalise to
  `P_UE`/`P_US`.
- **Local-clock qualification.** Sequential budgeted selection (the raw weights
  `q_UE`, `q_US`) is implementable by local event/site clocks only up to
  stopping at the fixed horizon or at early termination. Two distinct global
  renormalizations must not be conflated: conditioning budgeted sequential
  completion (dividing by `Q_UE`/`Q_US` to obtain `q/Q`; event = the budgeted
  selection takes all `L` steps without early termination) versus conditioning
  unrestricted feasible-slice membership (within-budget horizon; dividing the
  unrestricted raw law by `Z_UE`/`Z_US` to obtain `P^cond=P^raw/Z`; event =
  the unrestricted run reaches horizon `L` within budget at every prefix).
  Both require a global mass and are global post-selection/renormalization
  steps, not a local online clock, and `Z_L` and `Q_L` need not agree (C10:
  base horizon mass `1`, `Z=5/6`, `Q=1`; C13: `Z=1/3`, `Q=2/3`; C14:
  `Z=Q=1/2`). `P_UH`/`P_UC` require global word/class counting. C14's
  dead-end termination at horizon 5 is from the restricted action subset, not
  from budget exhaustion, and its normalized/conditioned values `1/3` are
  post-selected from the four-word feasibility slice.
- Peer files `attribution.py` (E2) and `scheduler_checks.py` (E4) in this shared
  directory pre-existed this subprogram and were not modified. No physical,
  quantum, gravitational, agency or evolutionary-selection claim is made.

## 7. Changed files

Latest correction (within this change set): clarified that `Z_L` is the
feasible-slice unrestricted mass (reaches horizon `L` **within budget** at
every prefix), not the bare horizon-reaching probability and not the budgeted
sequential completion mass `Q_L`; updated `LAW_CONVENTIONS`, docstrings,
Theorem 1(4), and C10-C14 text; added executable C10-C14 horizon/Z/Q witness
checks in `check_e3.py`/`test_e3.py` and the compact
`horizon_vs_feasible_mass_distinction` JSON block; refreshed manifest hashes.

Correction change set (all within `round2/e_scheduler_information/`):

- `experiments/spontaneous_organization/round2/e_scheduler_information/e3_core.py`
- `experiments/spontaneous_organization/round2/e_scheduler_information/run_study.py`
- `experiments/spontaneous_organization/round2/e_scheduler_information/check_e3.py`
- `experiments/spontaneous_organization/round2/e_scheduler_information/test_e3.py`
- `experiments/spontaneous_organization/round2/e_scheduler_information/data/e3_results.json`
- `experiments/spontaneous_organization/round2/e_scheduler_information/E3_README.md`
- `experiments/spontaneous_organization/round2/e_scheduler_information/E3_MANIFEST.json`

Preserved unchanged (outside this write scope):
`notes/spontaneous_organization/round2/E3_resource_constrained_scheduling.md`
(its earlier short summary predates the raw/normalized convention split and
C14) and the peer files `attribution.py`, `scheduler_checks.py`.
