# D2 — Minimal self-maintaining causal organizations: closure, repair, self-enabling, and incidental cores

*Round 2, Program D (Organizational necessity), D2 note. Additive only: the
only files written for this task are this note,
`experiments/spontaneous_organization/round2/d_organizational_necessity/d2_*.py`,
`.../D2_README.md`, and `.../data/d2_results.json`. No audit loop; no other
lane, orientation, protocol or frozen file is edited.*

**Mandatory reads completed in full before analysis.** `AGENTS.md`,
`DIRECTION.md`, `AUTONOMOUS_ORGANIZATION_AGENDA.md`,
`manuscript_necessary_fabric.md`,
`notes/spontaneous_organization/round2/orientation.md`,
`notes/spontaneous_organization/round2/OPERATOR_DIRECTIVE.md`. Governing
vision: `DIRECTION.md`. The companion Program-D files D1 (`d1_ablation.py`,
`d1_world.py`), D3 (`depth_families.py`) and D4
(`D4_necessity_vs_correlation.md`) are present in the same Round-2 tree; this
note does not depend on them or edit them.

**Status vocabulary.** `[theorem]` = proved for the declared finite model
class; `[finite exact]` = exact exhaustive enumeration/BFS of a declared
finite class; `[counterexample]` = exact finite witness delimiting a
definition or claim; `[boundary]` = scope/representation limitation;
`[open]` = unresolved. No blind discovery, independent-team, stochastic,
fair-schedule, asymptotic, physical, quantum, gravity, agency,
evolutionary-selection or novelty claim is made. Counts are verification
scaffolding, not progress measures.

## Report (≤250 words)

Program D asks what a minimal self-maintaining causal organization is. In
finite one-site-write local-event worlds without a clock I separate five
predicates on a nonempty role-site set K: static type closure, leak-free
closure, single-loss regenerative closure, one-shot single-site repair, and
robust D-closure of the whole repair attractor Attr(K). Self-enabling splits
into a maintenance-local guard and an ablation gateway (K enables capability
G; K ablated does not). A minimal core is an inclusion-minimal nonempty K.
Exact enumeration of ten witness worlds and all 64 (n=2) and 4,096 (n=3)
library worlds gives: (i) the mutual two-role core is {A,B}, while one role
type also needs two occurrences; (ii) no guarded singleton regenerative core
exists, and in guarded worlds with single-site damage no nonempty Attr(K) is
D-closed (both proved; 0 violations in 12,416 and 3,632 cases); (iii) minimal
sufficient cores can be multiple with empty intersection ({AB},{CD}), while
production-rule cuts and state-ablation cuts form different families; (iv)
apparent cores are incidental in three exact ways: bootstrap M is
formation-necessary and on every first-formation path but in no minimal core;
refresh-only C passes static type closure and is state-ablation necessary for
O=ABC yet cannot regenerate; unguarded setters and toggle noise satisfy
repair and even D-closure but fail the self-enabling guard. Predicate
encoding (O versus O∧M) and ablation semantics flip necessity verdicts. All
results are finite exact; no physical or asymptotic claim is made.

---

## 0. Orientation record (AGENTS.md)

1. **Conceptual question from `DIRECTION.md`.** What is the operational
   content of a *minimal* organization that maintains the conditions of its
   own continuation, and which apparent core components are actually
   necessary rather than formation scaffolds, predicate encodings, redundant
   alternatives, state-ablation artifacts or externally repaired noise?
2. **Alternative explanations and assumptions.** Apparent minimality may be
   supplied by: a static closure predicate that ignores loss; an external
   unconditional setter or raw resource; an initial seed/gateway; a success
   predicate that names the candidate component; a reference state containing
   redundant recovery capacity; an ablation operation whose semantics
   (token reset vs production-rule deletion) differs from the question; or a
   noisy process with no self-enabling guard. Assumptions declared: finite
   deterministic local-event worlds with one-site writes, no global clock,
   metric, lattice, topology, scheduler or probability law; roles are
   site-local occurrence predicates; target predicates, damage family,
   reference state and ablation semantics are declared per result.
3. **Advance, boundary, failure.** Advance is an exact separation of
   closure / repair / self-enabling predicates, exact minimal-core families
   for a transparent finite suite, and exact counterexamples locating when a
   core verdict is incidental. Boundary results include: no guarded singleton
   regenerative core; no D-closed Attr(K) in finite guarded worlds with
   single-site damage; minimal cores need not be unique or have nonempty
   intersection; state, rule and predicate-encoded cuts disagree. Failure
   would be treating static closure or unguarded repair as self-maintenance,
   identifying one minimal core with "the" necessary organization, or
   presenting this finite calibration as discovery/asymptotic/physical.
4. **Avoiding count/checklist progress.** The ten worlds, 4,160 library
   worlds, 10 pytest tests, 19 tamper probes and file hash are verification
   scaffolding. The load-bearing output is the predicate separation and the
   exact counterexample taxonomy in §4.
5. **Unresolved and possible redirection.** General conditions for robust
   core preservation under bursts of damage size k>1, weighted event costs,
   protected/undamageable roles, stochastic/fair-schedule repair, infinite
   and growing families, observer-relative role predicates, and the relation
   to D1 ablation, D3 depth and D4 class-level necessity/duality. Findings
   redirect away from a single canonical "minimal core" toward predicate- and
   ablation-indexed necessity claims.

---

## 1. Operational definitions

### 1.1 Finite local-event world

A world is `W = (V, (Q_v)_{v∈V}, E, x_0)` with finite site set `V`, finite
alphabet `Q_v` per site, finite event family `E`, and initial state
`x_0 : V → Q_v`. An event `e = (R_e, w_e, r_e)` has a finite read/write
footprint `R_e ⊆ V` containing its single write site `w_e`, and a partial
deterministic rule `r_e : ∏_{v∈R_e} Q_v ⇀ Q_{w_e}`. `e` is enabled at `x` iff
`r_e` returns a value; executing it changes only `w_e`. A finite history is a
legal event word; its length is the event cost, not a physical clock. There is
no adjacency, metric, lattice, global time, scheduler or probability law
unless explicitly declared as a specialization.

Each site has a declared **role-active** subset `A_v ⊆ Q_v` with raw value
`0 ∈ Q_v \ A_v`. For state `x`, `Active(x) = {v : x_v ∈ A_v}`. For a nonempty
set `K ⊆ V` of **role occurrences** (sites; not role types),
`Collect(K) = {x : Active(x) = K}`. All worlds below have `A_v = {1}` except
the ternary lifetime site `C` of `selfguard_refresh_only`, where
`A_C = {1,2}` and raw value 0 is inactive.

### 1.2 Predicates separated

All definitions are exact and decidable on finite state spaces.

* **Static type closure `TypeClosure(K)`** `[weak/static]`: every `r ∈ K` has
  a local event that can write `r` role-active on an assignment whose active
  sites all lie in `K`, where the write is either a creation from an inactive
  old value or a non-decreasing refresh (`old ≤ out` in the declared integer
  alphabet). Pure degradation (`2 → 1` while both are active) does not count.
  It ignores reachability, order, loss and damage.
* **Leak-free closure `LeakFree(K)`** `[COT-style production closure]`: from
  every `x ∈ Collect(K)`, every enabled event leads to `y` with
  `Active(y) ⊆ K`; no reaction inside `K` activates a site outside `K`.
* **Single-loss regenerative closure `RegenerativeClosure(K)`** `[self-
  maintaining core candidate]`: for every `r ∈ K`, from every
  `x ∈ Collect(K \ {r})` there is a finite legal history to `Collect(K)` all
  of whose states `z` satisfy `Active(z) ⊆ K`. Every single lost role is
  regenerable from the remaining roles alone, without outside role help.
* **One-shot repair** `Repair(K)` (core form): for every `x ∈ Collect(K)` and
  every reset of one active site of `K` to raw 0, there is a finite legal
  history back to `Collect(K)`; intermediate states are unrestricted. The
  exact measure is the worst-case minimum word length. `RepairTarget(O)` is
  the same from every state satisfying a declared predicate `O`, with damage
  resetting any single active site.
* **Robust D-closure `DClosure(K)`** `[Team-1 SM_∃ style]`: let
  `Attr(K) = {x : some legal history reaches Collect(K)}`. Let `D_1` reset any
  one active site of a state to raw 0. `DClosure(K)` holds iff for every
  `x ∈ Attr(K)` and every applicable single-site reset `d ∈ D_1`,
  `d(x) ∈ Attr(K)`. This quantifies over damage striking during an ongoing
  repair, unlike one-shot repair.
* **Maintenance-local self-enabling guard `GuardLocal(K)`**: no event can
  create a role in `K` from a `K`-local assignment (all active sites in its
  footprint lie in `K`) that has no active `K`-role. `GuardGlobal(K)` removes
  the local-assignment restriction: no assignment with zero active `K`-roles
  (roles outside `K` may be active) creates a `K`-role. Local says the core
  regenerates itself from its own roles; global additionally forbids outside
  roles from nucleating the core.
* **Ablation gateway `Gateway(K → g)`** `[self-enabling extension]`:
  capability site `g` is reachable from `x_0` in the intact world, and
  unreachable after resetting `K` in `x_0` and deleting every event that can
  create a `K`-role from an inactive value. It asks whether `K` is
  operationally necessary to enable a capability, not merely correlated with
  it.

### 1.3 Minimal cores and two ablation semantics

For a predicate `P`, a **minimal core** is an inclusion-minimal nonempty
`K ⊆ V` with `P(K)`. This is relative to the declared universe of role
occurrences, `P`, damage family, guard and world. Two ablations are kept
separate:

* **State ablation cut for `(O, x_ref)`**: inclusion-minimal nonempty `K`
  such that, from `x_ref` with sites `K` reset to raw 0, no state satisfying
  target `O` is reachable.
* **Rule-ablation core cut**: inclusion-minimal nonempty `K` such that,
  after deleting every event that can create a `K`-role, no nonempty
  `RegenerativeClosure` core remains.

`O`-encoded necessity (a predicate containing a candidate) and these two
world-level ablations are distinct; §4 gives exact flips.

---

## 2. Exact finite propositions

### Proposition 1 — no guarded role from none `[theorem, finite class; finite exact check]`

Let `E` be a finite event family in which every role-creating event reads a
currently held role on every local assignment where it creates a role. If
`Active(x_0) = ∅`, no finite legal history from `x_0` reaches a state with an
active role. *Proof.* Suppose a first step creates a role; before that step
no role is active, so the creating event has no held role to read, a
contradiction. ∎ In the exhaustive architecture library below, "guarded
world" means no unconditional `set_i` event is present; there are 16 (n=2)
and 512 (n=3) such worlds, with 0 violations (P1_violations 0 in both).

### Proposition 2 — no guarded singleton regenerative core `[theorem; finite exact check]`

If `K = {r}` is a singleton, `RegenerativeClosure(K)` and `GuardLocal(K)`
cannot both hold. *Proof.* `K \ {r} = ∅`, so regeneration requires a path
from an all-inactive state to a state with `r` active, all states having
active set `⊆ K`. The first transition that activates any role does so from a
`K`-local blank assignment and creates a `K`-role, violating `GuardLocal(K)`.
∎ Checked on all singleton `K` in the library (128 n=2 and 12,288 n=3 cases;
0 violations). The mutual two-role core and the same-type two-token core show
that size two is attained; the one-type world shows two *occurrences* suffice
without two distinct role types.

### Proposition 3 — guarded finite single-site-damage obstruction to D-closure `[theorem; finite exact check]`

Let `W` be finite, `D_1` the family resetting any one active site to raw 0,
and suppose no role is reachable from the all-inactive state (Proposition 1
guardedness). Then for every nonempty `K`, `Attr(K)` is nonempty (it contains
`Collect(K)`) and is **not** closed under `D_1`. *Proof.* Choose
`x ∈ Attr(K)` minimizing the number `|Active(x)|` of active sites. If
`|Active(x)| = 1`, resetting its sole active site reaches the all-inactive
state, which cannot reach `K`, so the successor is outside `Attr(K)`. If
`|Active(x)| ≥ 2`, resetting any active site gives a state with fewer active
sites; by minimality it is outside `Attr(K)` (otherwise `x` was not minimal).
In either case `Attr(K)` has a `D_1`-successor outside itself. ∎

Consequently, in this guarded finite class, *no* nonempty organization
satisfies the Team-1-style `SM_∃` condition "`Attr(K)` is D-closed" under
single-site damage. The obstruction is not an artifact of one tiny world: it
is the minimal-active-state argument. Exactly checked in the library:
3,632 guarded `(K, world)` cases (48 at n=2, 3,584 at n=3), all
`DClosure = false`, 0 violations, and all-inactive is in no `Attr(K)`. As
positive boundary controls, 17,320 unguarded `(K, world)` cases are D-closed
(104/144 at n=2, 17,216/25,088 at n=3), all requiring unguarded creation;
two explicit witness worlds are `unguarded_setter` and `toggle_noise`. The
theorem does not apply to worlds with undamageable/protected roles or damage
families that exempt single-site resets; those are open boundary cases.

### Finite exact non-uniqueness

`two_independent_cycles` has exactly two inclusion-minimal regenerative cores,
`{A,B}` and `{C,D}`, with empty intersection. `same_type_three_tokens` has
three, `{R0,R1}`, `{R0,R2}`, `{R1,R2}`, again empty intersection. Hence
"the minimal core" is not unique, and no single role occurrence is in every
minimal sufficient core; union of cores is not minimal.

---

## 3. Exact finite results

Run commands and exact outputs are in §6. Complete truth tables for every
nonempty site subset and every target predicate are in
`experiments/spontaneous_organization/round2/d_organizational_necessity/data/d2_results.json`
(SHA-256 `6c968318e50ce64b1fc9d8afb9755bf439e73b265bf78e5f927641f21c069c48`).
The table below abbreviates site lists (e.g. `AB` = `{A,B}`; `R0R1R2` = all
three). `Repair` = worst one-shot single-site reset cost for minimal repair
cores; `DClosure` = status of each minimal regenerative core; `State cut`
lists minimal state-ablation cuts for the primary target named in parentheses
from the stated reference state.

| World | Min `TypeClosure` | Min `RegenerativeClosure` | Min regen ∧ `GuardLocal` | Repair (worst) | DClosure | Min rule-ablation core cuts | State-ablation cuts |
|---|---|---|---|---|---|---|---|
| `mutual_two_role` (A,B; x0=10) | AB | AB | AB | 1 | false | A; B | `both_active`: AB @11 |
| `same_type_three_tokens` (R0,R1,R2; x0=100) | pairs | pairs | pairs | 1 | false | all 3 pairs | `≥2`: R0R1R2 @111; `≥1`: R0R1R2 @111 |
| `bootstrap_marker` (M,A,B; x0=100) | AB | AB | AB | 1 | false | A; B | `AB`: MAB @111, AB @011; `ABM`: M @111 |
| `two_independent_cycles` (A,B,C,D; x0=1010) | AB; CD | AB; CD | AB; CD | 1 | false | AC; AD; BC; BD | `cycle_disjunction`: ABCD @1111 |
| `selfguard_refresh_only` (A,B,C∈{0,1,2}; x0=111) | AB | AB | AB | 1 | false | A; B | `ABC`: C; AB @111 |
| `unguarded_setter` (A,B; x0=10) | A; B | A; B | ∅ | 1 | true | AB | `AB`: none @11 |
| `static_identity` (A; x0=1) | A | ∅ | ∅ | — | — | n/a (no core) | `A`: A @1 |
| `mutual_two_role_extension` (A,B,C; x0=100) | AB | AB | AB | 1 | false | A; B | `AB`: AB @110 and @111 |
| `extension_only` (R,C; x0=10) | ∅ | ∅ | ∅ | — | — | n/a (no core) | `R`: R @10 |
| `toggle_noise` (N0,N1; x0=00) | N0; N1 | N0; N1 | ∅ | 1 | true | N0N1 | `both_active`: none @11 |

### 3.1 Exact witness details (all from `data/d2_results.json`)

* **`mutual_two_role`** `[finite exact]`. Events: guarded `make_B_from_A`,
  `make_A_from_B`, `decay_A`, `decay_B`. `TypeClosure`/`RegenerativeClosure`/
  `Repair`/regen∧guard all have unique minimal core `{A,B}`. `LeakFree` also
  minimal `{A,B}`. `GuardLocal` and `GuardGlobal` hold for `{A,B}`
  (`guarded_global(A)` is false since `make_A` can be enabled from outside
  `K`). One-shot core repair: 2 cases, worst cost 1. `DClosure` fails with
  Attr size 3 and witness `from [0,1]`, reset B → `[0,0]`; the all-inactive
  state `[0,0]` has no enabled event and cannot reach both-active. Rule
  ablation: `single_site_kills_all_cores = {A: true, B: true}`; minimal rule
  cuts are `{A}` and `{B}`, whereas the minimal token state-ablation cut is
  `{A,B}` (`{A}` alone is repaired by B; `{B}` by A).
* **`same_type_three_tokens`** `[finite exact]`. Three occurrences of one
  role type; symmetric copy `j → i` for all ordered pairs plus decays.
  Minimal cores are the three pairs (role-type closure would show one type;
  occurrence closure needs two tokens). All pair cores repair in worst cost
  1; `DClosure` fails (Attr size 7; witness `from [0,0,1]`, reset R2 →
  `[0,0,0]`). Minimal `LeakFree` core is the whole set `{R0,R1,R2}`: any pair
  can copy to the third site. Minimal rule cuts are all three pairs; no
  single-site rule ablation kills all cores. Predicate strength matters:
  `O = "≥1 active"` has 7 states, repair fails on 3 cases (witness
  `[0,0,1]` reset R2 → `[0,0,0]`); `O = "≥2 active"` has 4 states and repairs
  in worst cost 1. The state-ablation cut for both targets from `[1,1,1]` is
  all three sites (resetting any two leaves a copy source and recovers; all
  three kills all events).
* **`bootstrap_marker`** `[finite exact; counterexample]`. `M` initial seed
  and `bootstrap_A_from_M`; guarded mutual A↔B; `drop_M_after_AB` releases M;
  no producer of M. Minimal regenerative/core∧guard/repair core is `{A,B}`;
  M is in no minimal core. Pre-first-AB reachable states are exactly `[1,0,0]`
  and `[1,1,0]`, both with M active; forcing M raw at x0 gives no reachable
  AB state (0 AB states), whereas x0=100 reaches `(1,1,1)` and `(0,1,1)`. M
  drop is reachable (`[0,1,1]`). `O=AB` has 2 states, repairs in worst cost 1,
  and minimal state cuts are `{M,A,B}` from `[1,1,1]` (M can re-seed A if
  both A,B are cleared while M survives) and `{A,B}` from `[0,1,1]` (M
  already shed). `O' = AB ∧ M` has 1 state, fails one-shot repair (witness
  `[1,1,1]` reset M → `[0,1,1]`; M has no producer), and has minimal state
  cut `{M}`. `GuardLocal({A,B})` is true; `GuardGlobal({A,B})` is false
  because the formation event reads M outside `{A,B}`. Rule cuts are `{A}`
  and `{B}`; ablating M leaves core `{A,B}`.
* **`two_independent_cycles`** `[finite exact; counterexample]`. Seeds
  `A,C`; two disconnected guarded cycles. Minimal cores `{A,B}` and `{C,D}`,
  intersection empty. `O = (A∧B)∨(C∧D)` has 7 states and repairs in worst
  cost 1. Core `{A,B}` has Attr size 12 (pure CD states cannot reach AB) and
  fails `DClosure` at `[0,1,0,0]` reset B → `[0,0,0,0]`; same for CD.
  Minimal rule cuts are exactly `{A,C},{A,D},{B,C},{B,D}`: one producer per
  cycle; no single-site rule ablation kills all cores. Minimal state cut for
  `O` from `[1,1,1,1]` is all four sites: any proper subset leaves a cycle
  or a regenerable partner.
* **`selfguard_refresh_only`** `[finite exact; counterexample]`. A↔B guarded
  pair; C has `renew_C_from_ABC` (`C=1` with A,B active → `C=2`) and
  `decay_C` (`2→1→0`), but no event creates C from 0. `TypeClosure(ABC)` is
  true, `TypeClosure(C)` is false; `RegenerativeClosure(ABC)` and repair fail.
  Core is `{A,B}`; `Repair(ABC)` fails on 2 states (witness `[1,1,1]` reset C
  → `[1,1,0]`, unrecoverable). `O=ABC` has 2 states, minimal state cuts are
  `{C}` and `{A,B}`; `{C}` is state-ablation necessary for O yet C is in no
  minimal regenerative core and is not individually self-maintaining. Rule
  cuts are `{A},{B}`; ablating C leaves `{A,B}`.
* **`unguarded_setter`** `[finite exact; boundary control]`. A,B decay;
  unconditional `set_A`, `set_B`. Minimal `TypeClosure`/`RegenerativeClosure`/
  `Repair` cores are the singletons `{A}` and `{B}`; no set satisfies
  regen∧`GuardLocal`. `DClosure` is true for both (Attr = all 4 states);
  `AB` is reachable from all-inactive `[0,0]`; minimal state-ablation cut for
  `O=AB` is empty (even total reset recovers by `set_A`, `set_B`). Minimal
  `LeakFree` core is `{A,B}`. Rule-ablation minimal cut is `{A,B}` (one
  setter left gives a singleton core; both removed gives none).
* **`static_identity`** `[finite exact; boundary control]`. Enabled
  `renew_A` maps `1→1`; no decay; state space 2, reachable `{[1]}`.
  `TypeClosure(A)` true; `RegenerativeClosure`, `Repair` empty; `GuardLocal`
  vacuously true. `O=A` has 1 state, repair fails (reset A → `[0]`), state
  cut `{A}`. Enabled identity renewal is not a successor and not repair.
* **`mutual_two_role_extension`** `[finite exact]`. Mutual AB plus
  `make_C_from_AB` and `decay_C`. Minimal core `{A,B}`. `GuardLocal(A,B)` and
  `GuardGlobal(A,B)` true; `LeakFree(A,B)` false (make_C creates outside
  `K`), `LeakFree` minimal core is `{A,B,C}`. Gateway `{A,B} → C` true
  (intact reachable; after AB ablated C unreachable). Rule cuts `{A},{B}`;
  state cut for `O=AB` is `{A,B}` from `(1,1,0)` and `(1,1,1)`. Repair core
  worst cost 1.
* **`extension_only`** `[finite exact; counterexample]`. R decays and no
  event creates R; while R active, `unlock_C_from_R` sets C active (C also
  decays). No regenerative/repair core exists; `Repair(R)` fails on both R
  states (witness `[1,0]` reset R → `[0,0]`); R forced raw at x0 makes C
  unreachable (0 states), intact x0 reaches C. Gateway `{R} → C` true: a
  capability can be self-enabled by an organization that cannot maintain
  itself.
* **`toggle_noise`** `[finite exact; noisy control]`. Both events enabled in
  all 4 states and flip their site. Minimal type/regenerative/repair cores
  are `{N0}` and `{N1}`; no set satisfies regen∧guard. `DClosure` true for
  both cores (Attr all 4); `Repair` of `O=both active` succeeds (worst 1);
  state cut for `O` is empty (total toggle reset recovers). The guard, not
  repair/D-closure, excludes this noise.

### 3.2 Exhaustive architecture library (exact counts)

For n sites, the library has `n` decays, `n(n−1)` guarded directed copies
(`j → i` requires `i` raw and `j` active), and `n` unconditional setters; all
subsets of these events (`2^6 = 64` worlds at n=2, `2^12 = 4,096` at n=3).
Results from `d2_exhaustive.py`, stored under `exhaustive_family`:

| Check | n=2 | n=3 |
|---|---:|---:|
| worlds | 64 | 4,096 |
| worlds with no unguarded `set_i` (guarded-empty) | 16 | 512 |
| P1 violations (role reachable from all-inactive in guarded world) | 0 | 0 |
| P2 singleton cases checked / violations | 128 / 0 | 12,288 / 0 |
| P3 guarded `(K,world)` Attr cases / D-closed | 48 / 0 | 3,584 / 0 |
| all-inactive in `Attr(K)` in guarded worlds | 0 | 0 |
| P3 unguarded Attr cases / D-closed positive controls | 144 / 104 | 25,088 / 17,216 |

The library is a finite architecture family, not all possible local-event
rules; Propositions 1–3 are analytic, and these counts are exact corroboration
within the declared family.

---

## 4. Counterexamples: when an apparent core is incidental

All certificates are in §3.1 and `data/d2_results.json`.

1. **Formation scaffold / initial-condition incumbency.**
   `bootstrap_marker`: M is active on every state of every path from x0 to the
   first AB state; forcing M raw at x0 makes AB unreachable; yet M lies in no
   minimal regenerative/repair core, global/local guard for AB separates its
   formation role from maintenance (`GuardLocal(AB)` true, `GuardGlobal(AB)`
   false), and after `drop_M_after_AB` the M-free state `[0,1,1]` maintains AB
   with repair cost 1. M is also a *recovery resource* when AB is totally
   lost while M survives (`O=AB` state cut `{M,A,B}` from `[1,1,1]`), so
   "necessary" flips with the reference state: `{A,B}` when M is gone,
   `{M,A,B}` when M is present. Apparent core = trajectory invariant, not
   maintenance core.
2. **Predicate-encoded necessity.**
   Same world: `O' = AB ∧ M` has one state, every successful state contains M,
   and the minimal state cut is `{M}`, but `RepairTarget(O')` fails exactly on
   M damage because M is unproduced. This is definitional necessity: changing
   the predicate encodes the candidate; compare `O=AB` where M is not in any
   core. This mirrors the model-relativity of actual-cause verdicts in
   Halpern–Pearl (their §1, p. 3 of preprint) and the need for minimality to
   prune inessential conjuncts (AC3, Definition 3.1, p. 10; sneezing example
   p. 14). Companion D4 treats predicate encoding and cut/core duality
   formally.
3. **Refresh-only / static closure without repair.**
   `selfguard_refresh_only`: `TypeClosure(ABC)` passes and `{C}` is a minimal
   state-ablation cut for `O=ABC`, yet C has no producer from 0;
   `RegenerativeClosure(ABC)` and repair fail (witness reset C → `[1,1,0]`).
   `static_identity`: enabled `renew_A` is an identity no-op; `TypeClosure(A)`
   passes but there are no non-identity successors and repair fails from
   `[0]`. Static closure is not a self-maintaining core.
4. **Ablation-semantics artifact.** In the same `mutual_two_role` world,
   production-rule ablation finds `{A}` and `{B}` each a minimal cut
   (`make_A` deletion leaves no regenerative core), while token state
   ablation finds only `{A,B}` (`{A}` is repaired by B and `{B}` by A). In
   `same_type_three_tokens` and `two_independent_cycles`, minimal sufficient
   cores are pairs but state-ablation cuts are all occurrences (3 and 4
   respectively) because a single loss is repairable; rule cuts are a third
   family (all pairs, or one producer per cycle). Thus "the core" cannot be
   read off one ablation operation.
5. **External repair / noise masquerading as self-maintenance.**
   `unguarded_setter` and `toggle_noise` pass one-shot repair and even
   `DClosure` (Attr = all 4 states), and have empty state-ablation cuts
   (total reset recovers); they fail `GuardLocal` and `GuardGlobal`, and
   `toggle_noise` has every event enabled in every state. `unguarded_setter`
   minimal cores are singletons. Without the self-enabling guard, "repair
   closure" cannot separate self-maintenance from an external reset or pure
   toggle noise; Proposition 3 else shows guarded finite worlds with
   single-site damage cannot satisfy D-closure at all.
6. **Role-type vs role-occurrence.**
   `same_type_three_tokens`: one role type, yet every minimal occurrence core
   has two sites and there are three minimal cores with empty intersection.
   A type-level closure that collapsed duplicate tokens to one type would
   miss the repair-relevant multiplicity (two tokens allow one to regenerate
   the other; one token cannot; all-inactive cannot bootstrap).
7. **Predicate strength on the same dynamics.**
   `same_type_three_tokens`: `O≥1` is not repair-closed (last token loss
   unrecoverable), while `O≥2` is repair-closed with worst cost 1; the
   minimal cores are pairs in both cases. Self-maintenance is properly
   attributed to declared cores, not to arbitrary state predicates.

---

## 5. Primary-source literature comparison

External evidence label: **[primary-read]** = full text/PDF fetched and read
for this note (page numbers of the fetched PDF/preprint, not publisher
pagination unless stated); **[metadata]** = journal volume/page/DOI from
publisher/PubMed/search metadata, not independently checked on a publisher
PDF. Quotations from OCR text (Varela et al.) are normalized; OCR is
qualified.

| Source | Exact locator and content used | Relation to this note |
|---|---|---|
| Dittrich, P. & Speroni di Fenizio, P. (2007), "Chemical Organisation Theory", *Bull. Math. Biol.* 69(4):1199–1231, DOI 10.1007/s11538-006-9130-8. Preprint PDF https://users.fmi.uni-jena.de/~dittrich/p/DS2007.pdf (read, 38 pp; journal citation [metadata]). | **[primary-read]** Def. 3 closed set (PDF p. 6); Def. 10 self-maintaining via flux vector `v > 0` on enabled reactions and `Sv ≥ 0` (PDF p. 8); Lemma 12 self-maintaining ⇒ semi-self-maintaining (p. 10); Def. 13 organisation = closed + self-maintaining (p. 11); note empty set always self-maintaining and full set always closed (p. 11). | Their `closed` is close to our `LeakFree`; their `self-maintaining` is a static flux condition, with no event order, loss repair, guard or gateway. Our suite separates these and shows closure can pass while repair fails. No claim that our predicates are their concepts; `LeakFree` is explicitly labelled COT-style. |
| Montévil, M. & Mossio, M. (2015), "Biological organisation as closure of constraints", *J. Theor. Biol.* 372:179–191, DOI 10.1016/j.jtbi.2015.02.029. Preprint PDF https://raw.githubusercontent.com/mmontevil/montevil.org/refs/heads/master/pdf/2015-MM-Organisation-Closure-Constraints.pdf (read, 23 pp; journal citation on PDF p. 1). | **[primary-read]** Def. 4 (Closure): each constraint depends directly on another in `𝒞` and at least one other depends on it (pp. 12–13); strict closure condition 3: `𝒞` cannot be split into two closed sets (p. 13); footnote 23 single closed chain (p. 13); p. 15: closure is ascribed to "maximally closed systems"; no subsystem of a closed encompassing set is said to realise closure (note 28). | A substantive definitional contrast: their closure is maximal/whole-system and strict closure forbids splitting, whereas our minimal cores are inclusion-minimal. In `two_independent_cycles` the union splits (fails their strict closure) while each split cycle is a minimal core in our operational sense. The two notions answer different questions (whole realization vs least maintenance support), not a refutation. |
| Varela, F. G., Maturana, H. R. & Uribe, R. (1974), "Autopoiesis: the organization of living systems, its characterization and a model", *BioSystems* 5(4):187–196, DOI 10.1016/0303-2647(74)90031-8. OCR PDF https://homepages.math.uic.edu/~kauffman/MUV.pdf (read, 10 pp; OCR garbled; journal citation [metadata]). | **[primary-read, OCR-qualified]** §3 autopoietic organization defined as a unity by a network of productions whose components participate recursively in the same network and realize it as a unity (PDF p. 2); §2 same organization may be realized in different components (p. 2); §8D "all the components … are necessary when they participate … and none is determinant" (p. 6, OCR-normalized); §9 key condition 6 admits unproduced components only if necessary permanent constitutive components (p. 7). | Prior art for generative circular closure and for rejecting a single determinant component. Lacks an operational minimal-core/ablation criterion; our counterexamples give exact senses in which a component can be formation- or refresh-necessary yet not in any minimal maintenance core, and minimal cores can be multiple with empty intersection. No novelty claim for autopoiesis/closure concepts. |
| Steel, M., Hordijk, W. & Smith, J. (2013), "Minimal autocatalytic networks", *J. Theor. Biol.* 332:96–107 (journal citation [metadata]); arXiv:1212.4450v1 [q-bio.MN], 18 Dec 2012, 28 pp, https://arxiv.org/abs/1212.4450 (read). | **[primary-read, arXiv pagination]** RAF definition (p. 4); union of RAFs is an RAF ⇒ unique maximal RAF; many irrRAFs, defined as no proper sub-RAF (p. 4); Lemma 3.1 constructive F-generation ordering (p. 6); Lemma 4.1 F-generated ⇒ COT organization, converse fails (pp. 8–9); nonempty COT organisation NP-complete vs RAF polynomial (p. 9); Theorem 3 MIN-RAF NP-complete and counting #P-complete (p. 13); p. 20 discussion that an organisation need not be buildable from food. | Prior art for non-unique inclusion-minimal sufficient units: irreducible RAFs can be multiple and smallest RAF is hard to find. Our minimal cores are local-event regenerative/repair cores, not RAF sets (no catalysis/F-generation); our two-cycle and three-copy worlds are tiny exact analogues of multiple minimal sufficient units, but we add the closure/repair/guard separations, the D-closure obstruction, and ablation-semantics flips. No novelty claim for multiple minimal cores or for unique-maximal vs multiple-minimal contrast. |
| Hordijk, W., Kauffman, S. A. & Steel, M. (2011), "Required levels of catalysis for emergence of autocatalytic sets in models of chemical reaction systems", *Int. J. Mol. Sci.* 12(5):3085–3101, DOI 10.3390/ijms12053085, https://www.mdpi.com/1422-0067/12/5/3085 (HTML sections read; appendix not read). | **[primary-read for used sections]** §2 RAF definition; §3.1 modified RAF definition; §3.2 RAF algorithm returns the unique maximal RAF or empty (same MDPI article). | Supports the standard RAF definition/maximality statement summarized above; used only as background, no claim about catalysis levels or origin-of-life probability. |
| Halpern, J. Y. & Pearl, J. (2005), "Causes and explanations: a structural-model approach. Part I: Causes", *Brit. J. Philos. Sci.* 56(4):843–887, DOI 10.1093/bjps/axi147; preprint PDF https://www.cs.cornell.edu/home/halpern/papers/actcaus.pdf (read, 41 pp; journal citation [metadata]). | **[primary-read, preprint pagination]** actual-cause verdicts are relative to a structural model (preprint p. 3); Definition 3.1 AC1, AC2(a,b), AC3 minimality (p. 10); Example 3.2 disjunctive two-arsonist scenario: both `ML1=1` and `ML2=1` are causes though neither is but-for (pp. 12–14); AC3 prunes inessential conjuncts such as sneezing (p. 14). | Prior art for model/predicate-relativity and minimality of causes; overdetermination parallels multiple minimal sufficient cores with empty intersection, and our `O` vs `O∧M` flip parallels their model-variable choice. Our ablation cuts are organizational interventions on a declared event world, not an actual-cause definition; no claim that HP suffices for organization. Companion D4 develops the formal duality. |

**What is not claimed novel.** Closure/self-maintenance separation, non-unique
minimal sufficient sets, autopoietic circular production, and minimality/
overdetermination of causes all have prior art above. The contribution here is
the exact operational separation of static closure, single-loss regeneration,
one-shot repair, D-closure, two self-enabling predicates and two ablation
semantics on the same finite worlds, with exact incidental-core
counterexamples and the guarded finite D-closure obstruction.

---

## 6. Scope, verification and residual risks

### Verification commands (run in the experiment directory)

```bash
python3 d2_study.py --check
python3 -m pytest -q d2_test.py
python3 d2_verify.py
```

Observed: `d2_study --check PASS` (sha256
`6c968318e50ce64b1fc9d8afb9755bf439e73b265bf78e5f927641f21c069c48`);
pytest 10 passed; `d2_verify PASS` with manual-expectation checks passed,
recomputed results exactly equal to `data/d2_results.json`, and 19/19 tamper
probes rejected. All arithmetic is exact integer/Boolean/BFS; no floats,
sampling or Monte Carlo. Every nonempty subset of every witness world and
every target has its exact truth row in `data/d2_results.json`.

### Scope and residual risks

* **Finite and small.** Ten hand-designed deterministic worlds (state spaces
  2–16) plus a finite architecture library (64 and 4,096 worlds of a 3-type
  event vocabulary). Not all local-event worlds; Propositions 1–3 are proved
  for the stated finite class and corroborated, not replaced, by the library.
* **Definition-relative cores.** "Minimal core" is relative to the declared
  role-occurrence universe, target predicate, damage family, guard and
  ablation semantics; this study demonstrates the dependence rather than
  fixing a canonical notion. No claim that role occurrence is the only or
  best representation of organization.
* **Damage model.** Only single-active-site resets to raw 0 are analysed
  (plus all-site total reset via state cuts). Bursts of size k>1, weighted
  event costs, damage that creates rather than removes sites, protected/
  undamageable roles, and stochastic/fair-schedule damage are open; the
  D-closure obstruction is specific to single-site resets in guarded finite
  worlds.
* **No temporal/fairness/asymptotic claim.** Event counts are word lengths,
  not physical time; no probability, typicality, extinction or infinite
  family result. D3 addresses depth families; D1 addresses pathway-world
  ablation; D4 addresses class-level necessity and predicate/cut duality.
* **Literature limits.** Primary sources were fetched/read as recorded, but
  journal pagination was often metadata-only; Varela et al. OCR is imperfect;
  Steel et al. page numbers are arXiv preprint pages. No exhaustive
  systematic review and no external novelty claim.
* **No physical/quantum/gravity/agency/selection lift.** None is assumed,
  derived or claimed; any such lift would require explicit additional axioms.

---

## 7. Summary for synthesis

1. The minimal self-maintaining occurrence core in the basic guarded world is
   the two-role mutual pair `{A,B}`; one role type with two copied occurrences
   also suffices, and no guarded singleton regenerative core exists.
2. Static `TypeClosure`, `LeakFree`, `RegenerativeClosure`, one-shot
   `Repair`, robust `DClosure`, `GuardLocal`/`GuardGlobal` and `Gateway` are
   pairwise non-equivalent; exact witnesses separate every needed pair.
3. Guarded finite worlds with single-site damage cannot have a D-closed
   repair attractor for any nonempty organization; D-closure at this
   granularity requires unguarded creation (or a protected/undamageable role
   not modelled here).
4. Minimal sufficient cores need not be unique and can have empty
   intersection; token state-ablation cuts, production-rule cuts and
   predicate-encoded cuts are different families; formation scaffolds,
   refresh-only components, redundant alternatives, static identity renewals,
   unguarded setters and toggle noise each give exact incidental-core
   counterexamples.
