# W11-A — Constructive asynchronous local consumptive worlds: a finite positive family, multi-dimensional organization profile, and five controls

*Wave-11 lane A (replacement constructive lane). Read `DIRECTION.md` in full first, then `notes/computation_as_spacetime/wave11/WAVE11_BRIEF.md`, `notes/computation_as_spacetime/wave10/{STATUS_WAVE10.md,SYNTHESIS_WAVE10.md,W10-A_meaningful_regularity.md,W10-G_endogenous_coupling.md,W10-J_fresh_alternative.md}`. No prior file edited; no commit; no staged files. Per the task instruction, no `web_search`/`fetch_content` and no literature survey were run; this is a compact constructive modeling note plus deterministic stdlib lab. No novelty, physical, quantum, geometric-dimension, curvature, agency or selection claim is made. The overall program is not completed.*

**Evidence labels.** `[D]` definition/derivation; `[P]` proof in this note; `[E]` exact finite lab result in `results.json`; `[I]` independent checker recomputation; `[T]` unittest; `[H]` hash readback; `[S]` declared supplied data; `[B]` boundary/negative result; `[O]` open. Counts of states/runs/tests/checks are audit evidence only, not conceptual progress.

---

## 0. Orientation record (per `AGENTS.md`, citing `DIRECTION.md`)

1. **Conceptual question from `DIRECTION.md`.** What must a causal fabric possess for coherent, extended, *sustained generative* computation — distinctions maintained, transformations continuing, new organization arising and interacting without annihilation under intervention/resource constraints — and which global structures are compatible with local computational relationships? This lane redirects from Wave-10 boundary/anti-spectator no-go work to a concrete constructive question: can a locally specified, open-ended asynchronous causal world maintain, repair and cumulatively build organized structure with no global clock, scheduler, metric, lattice or designated persistent module, and how is that organization measured without a single scalar?
2. **Alternative explanations and assumptions held open.** The model is an asynchronous consumptive local reaction/assembly world on a declared finite carrier graph; events are rule instances consuming tokens and producing fresh tokens; the causal fabric is the token-provenance event poset; any maximal event sequence is an admissible run. No global time, advancing present, foliation, scheduler, metric, dimension, lattice, physical substrate or observer frame is installed. The supporter budget (initial tokens and fixed rule set), interface vocabulary `{F,A,C,D,T}`, structural basis `{C,D,T}`, carrier graph, observation predicate and damage protocols are all explicitly supplied `[S]`. Logical viability is kept distinct from evolutionary selection; existence in a run is kept distinct from observer accessibility; low carrier diameter is not treated as spatial dimension.
3. **What counts as conceptual advance, boundary result or failure.** *Advance:* a concrete exact world family in which sustained maintenance, local structural repair and cumulative structure are consequences of local consumptive composition, characterized by a multi-dimensional operational profile and sharp controls separating dead/static/noisy/preprogrammed/spectator-hardened worlds. *Boundary:* exact finite separation or an honest negative result (e.g., a repair that fails under adversarial continuation). *Failure:* another anti-spectator no-go variant, a supplied persistent structure relabeled as emergent, a scalar that rewards static or noisy behavior, or test/check counts presented as progress.
4. **Avoiding proxy progress.** The load-bearing question is whether the positive world actually maintains an active component through turnover, repairs structural damage locally, and builds new structural interfaces relative to a declared budget/interface basis, and whether the controls fail on the load-bearing dimensions rather than merely being different. Counts of states, maximal runs, tests and checks below are verification hygiene only; the conceptual content is the constructive mechanism and its exact separations/limits.
5. **Unresolved/redirection preview.** The positive family does maintain, repair (structurally, robustly) and accumulate; it does **not** manufacture mass or semantic novelty beyond its supplied interface vocabulary/food budget (consistent with W10-J's role cap and mass accounting), and repair of total loss of the active species at a site is only partial under arbitrary maximal continuations (`[B]`; exact non-uniformity below). Unbounded type/interface growth is left to W11-C; derived geometry/carrier comparison to W11-D; multi-structure coupling to W11-F.

---

## 1. Models, causal fabric and declared support

### 1.1 World and local rules `[D]`/`[S]`

A **world** is `W = (G, ρ, x₀)`:
- `G = (V,E)` is a finite carrier graph with sites `V` and undirected edges `E`; `G` is supplied and is not claimed to be spatial geometry.
- `ρ` is a fixed uniform local rule set. Species/interface vocabulary is `{F, A, C, D, T}`: `F` food/resource, `A` active unit, `C` structural unit (level 1), `D` dimer (level 2), `T` trimer (level 3). `ρ` for the positive family has five rules:
  - `R1` site: `A + F → 2A` (active replication consuming food);
  - `R2` site: `2A → A + C` (consumptive differentiation/assembly; keeps ≥1 A);
  - `R3` site: `2C → D` (dimerization);
  - `R4` site: `C + D → T` (trimerization);
  - `R5` edge `u→v`: `2A_u + F_u → A_u + A_v + C_u` (oriented local recruitment; source keeps ≥1 A, neighbor gains an active unit, source gains a structural unit).
  The rules are site/edge-uniform and mention no site index, module, target pattern, stage or repair template; no rule encodes the target organization.
- `x₀` is a finite token multiset at sites. Positive-family initialization: `A=1, F=m_v, C=D=T=0` at every site `v` (all lab rows use uniform `m_v=m≥2`). Thus the only supplied tokens are one active seed per site and food; no `C/D/T` target structure is supplied.
- A **state** assigns nonnegative integer counts `(F,A,C,D,T)` to each site. An **event** is an enabled rule instance at a site or oriented edge; it consumes the specified input tokens and produces fresh output token instances (catalysts on both sides are consumed and regenerated). A **run** is a finite sequence of enabled events; it is **maximal** if no event is enabled in its final state. There is no global clock/scheduler: every maximal sequence is an admissible run; the lab's enumeration order is analysis only.

**Token-provenance causal fabric `[D]`.** Each event consumes token instances carrying producer-event provenance and produces fresh token instances with that event as producer. Define `e ≺ f` if a token produced by `e` is consumed by `f` (transitively closed). This is a finite event DAG with no global time coordinate; concurrent token-disjoint events are incomparable. In the lab, `ProvenanceSim` builds this DAG and computes event causal depth.

### 1.2 Termination and basic invariants `[P]`

Define mass weights `F=1, A=1, C=1, D=2, T=3`; total mass `Mtot = Σ_v (F_v + A_v + C_v + 2D_v + 3T_v)`, structural mass `S = Σ_v (C_v + 2D_v + 3T_v)`. Every rule conserves `Mtot` (R5: `2A+F` mass 3 → `A+A+C` mass 3; others immediate). Define the lexicographic measure
`Φ = (ΣF, ΣA, Σ(C+D+T))`. Each event strictly decreases `Φ`: R1/R5 decrease `ΣF` by 1; R2 decreases `ΣA` by 1; R3/R4 decrease `Σ(C+D+T)` by 1. Hence **every run is finite** and every maximal run terminates (no fairness/liveness assumption is needed). For positive initialization, `A_v ≥ 1` is invariant at every site: R1 increases A; R2/R5 require `A_v≥2` and leave `A_v−1≥1`; R3/R4 do not touch A.

### 1.3 Supporter budget and interface basis `[S]`/`[D]`

For positive rows the **declared supporter budget** is the initial token multiset only: `n` active seeds `A` (mass `n`) plus `M = Σ_v m_v` food `F` (mass `M`), total mass `B = n + M` (plus the fixed five-rule set, declared once). The **declared interface basis** is species `{F,A,C,D,T}` with structural types `{C,D,T}`, assembled types `{D,T}` and levels `C=1, D=2, T=3`. Cumulative-new-structure measurements are reported as a vector relative to `B` and this basis (not a scalar); we do not claim any mass or type outside the supplied vocabulary is created.

---

## 2. Multi-dimensional operational organization profile `[D]`

No single scalar is used. For a world/run family we report four component vectors:

1. **Persistence through damage/interventions `P_dmg`.** For a declared mid-state and damage map (delete one `D`; clear all `C/D/T` at a site; delete all `A` at a site), report immediate predicate survival and the exact fraction of maximal continuations in which the organization predicate is restored, plus minimum repairs.
2. **Local repair/recovery `R_rep`.** Report whether repair exists from the damaged state using only residual local tokens/rules (no fresh supplied replacement), minimum number of events to restore, fraction of all maximal continuations restoring, number of terminal states restoring, and causal cone radius of the repair (0 = same-site; 1 = neighbor import via edge rule).
3. **Cumulative new structure `A_accum` relative to `(B, basis)`.** Report the vector: terminal structural mass `S`, ratio `S/B`, per-site structural mass range, assembled token range, number of structural interface types present, max assembly level, number of distinct terminal structural configurations, and counts/identity of maximal runs. Initial structural mass is 0 for the positive family.
4. **Causal reach/cost `C_reach`.** From token-provenance event DAGs: causal depth (longest event-chain length) to deliver an active token to carrier distance `d`, events and food cost, and comparative carrier protocol (path vs star). No metric or dimension is inferred from the carrier.

The positive **organization predicate** `Org(x)` `[D]` is: (i) every site has `A_v ≥ 1`; (ii) every site has structural mass `S_v = C_v + 2D_v + 3T_v ≥ 1`; (iii) at least one assembled token (`D` or `T`) exists somewhere. `Org` is false initially (no structure), becomes true during growth, and is preserved at every terminal for the positive rows (`[P]` below). It is a declared observation predicate relative to the declared interface basis `[S]`, not an intrinsic property of an unmeasured fabric.

---

## 3. Positive family: exact results

### 3.1 All-parameter theorem for the positive family `[P]`

**Theorem 1.** Let `G` be any finite graph, `m_v ≥ 1` for all `v∈V`, and initialize `A_v=1, F_v=m_v, C_v=D_v=T_v=0`. Let `M = Σ_v m_v` and `n=|V|`. Then in **every** maximal run:
1. the run is finite (termination measure `Φ`);
2. `Mtot = n + M` is invariant, and at the terminal state `F_v=0`, `A_v=1` for every site, and structural mass `S = M` exactly;
3. the event counts satisfy `#R1 = #R2`, `M = #R1 + #R5`, and `S = #R2 + #R5`, hence `S = M`;
4. every site has terminal structural mass `S_v ≥ 1`;
5. if `M ≥ 2`, the terminal state contains at least one assembled token (`D` or `T`), and `Org` holds; terminal structural configurations satisfy `C∈{0,1}`, `C=1 ⇒ D=0`, and `2D + 3T + C = M`.

*Proof sketch.* (1) `Φ` strictly decreases (1.2). (2) Terminal `A_v≥1` and no R2 enabled imply `A_v=1`; then no R1 enabled implies `F_v=0`; mass accounting gives `S = Mtot − n = M`. (3) Total A balance `n + #R1 − #R2 = n` (R5 conserves total A) gives `#R1=#R2`; `F` is consumed only by R1/R5 (one per event) and all `F` is consumed, so `M=#R1+#R5`; each R2 and each R5 creates one C (unit structural mass), and R3/R4 conserve structural mass, so `S=#R2+#R5=M`. (4) Since terminal `F_v=0` and `m_v≥1`, at least one event consuming `F_v` fired at `v`: either a site `R1` at `v` or an `R5`-from-`v`. `R1` makes `A_v` rise from `A_v≥1` to `A_v≥2`; `R5`-from-`v` requires `A_v≥2`. Thus `A_v` becomes at least 2 at some time. Since terminal `A_v=1`, some later event at `v` must reduce `A_v` by one; the only such events are `R2` (`2A→A+C`) and `R5`-from-`v` (`2A_v+F_v→A_v+A_w+C_v`), and each creates a `C` token fixed at `v`. If instead `v` receives an `R5` arrival, `A_v` rises by one (from `A_v≥1` to `A_v≥2`); the same terminal-`A_v=1` argument forces a later `R2` or `R5`-from-`v` at `v`, again creating `C` at `v`. Structural mass at `v` is never moved or decreased (`R3`/`R4` conserve it at `v`, and no rule moves structural tokens), so terminal `S_v≥1`. (5) Terminal structural conditions are `C≤1` (R3 disabled) and not(`C≥1` and `D≥1`) (R4 disabled); if `D=T=0` then `S=C≤1`, contradicting `S=M≥2`; so some `D/T` exists, and `Org` holds since all `A_v=1≥1` and all `S_v≥1`. ∎

The theorem is a genuine scheduling-independent result: every maximal run ends in the same total structural mass and in `Org`, although the *distribution* of `C/D/T` across sites and assembly level varies (profile is multi-dimensional; exact terminal catalogues are in `results.json`).

### 3.2 Exact finite family rows `[E]`/`[I]`

All rows were exactly enumerated by the lab and independently recomputed by `check_w11a.py` (95/95 checks). `G` is supplied: `P_n` path, `C_n` cycle. `states` = reachable states, `terms` = terminal states, `runs` = exact number of maximal event sequences (DP on the acyclic state graph), `org_runs` = runs whose terminal satisfies `Org`.

| row | n,m | M | states | terms | maximal runs | org_runs | S | S/(n+M) | assembled range | max-level range | #types-present range |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|---|---|
| P2_m2 | 2,2 | 4 | 75 | 3 | 1,296 | 1,296 | 4 | 2/3 | [1,2] | [2,3] | [1,2] |
| P2_m3 | 2,3 | 6 | 388 | 5 | 3,330,558 | 3,330,558 | 6 | 3/4 | [2,3] | [2,3] | [1,3] |
| P2_m4 | 2,4 | 8 | 1,669 | 10 | 12,286,304,210 | 12,286,304,210 | 8 | 4/5 | [2,3,4] | [2,3] | [1,2,3] |
| P2_m5 | 2,5 | 10 | 5,489 | 13 | 57,152,640,943,766 | same | 10 | 5/6 | [3,4,5] | [2,3] | [1,2,3] |
| C3_m2 | 3,2 | 6 | 955 | 13 | 9,952,032 | 9,952,032 | 6 | 2/3 | [1,2,3] | [2,3] | [1,2,3] |
| C3_m3 | 3,3 | 9 | 12,632 | 16 | 41,756,037,591,444 | same | 9 | 3/4 | [3,4] | [3] | [1,2,3] |
| P3_m2 | 3,2 | 6 | 833 | 9 | 8,326,474 | 8,326,474 | 6 | 2/3 | [1,2,3] | [2,3] | [1,2,3] |

For every row the independent checks confirm: mass conserved on every transition; `Φ` strictly decreasing on every transition; `A_v≥1` at every reachable state; all terminal states have `F=0`, `A=1`, `S=M`, and `Org`. The vector values vary across terminal states even with fixed `S=M` (e.g. `P2_m4`: terminal assembled tokens `{2,3,4}`, types-present `{1,2,3}`, per-site structural masses vary), demonstrating why a single scalar (even total structural mass) is insufficient.

### 3.3 Local repair/recovery exact rows `[E]`/`[I]`

Mid-state for `n` sites and `m=4`: each site `(F=2, A=1, C=0, D=1, T=0)`, reachable from the initial state by the explicit uniform prefix `R1,R2,R1,R2,R3` at each site (so the state is produced by local rules and residual food remains). Damage is applied at site 0:
- `del_D`: delete one `D` (here clears the only structure at site 0);
- `clear_struct`: clear all `C/D/T` at site 0 (identical state in this mid-state);
- `del_A`: delete all `A` at site 0, leaving residual `F=2, C=0, D=1` there.

`min_ev` = minimum events to restore `Org` from the damaged state (BFS). `org_runs / runs` is the exact count/fraction of maximal continuations restoring `Org`; `org_terms / terms` counts terminal states satisfying `Org`.

| carrier | damage | org immediate | min_ev | org_runs / runs | org_terms / terms |
|---|---|---|---:|---:|---:|
| P2 | del_D / clear_struct | false | 2 | 4,649 / 4,649 = 1 | 4/4 |
| P2 | del_A | false | 2 | 55 / 62 ≈ 0.8871 | 4/6 |
| C3 | del_D / clear_struct | false | 2 | 146,039,688 / 146,039,688 = 1 | 20/20 |
| C3 | del_A | false | 2 | 1,360,012 / 1,376,364 ≈ 0.9881 | 15/21 |

**Reading.** Structural damage at a site is repaired in **every** maximal continuation on both carriers, using only residual food at that site and local rules, by 2 events (e.g. `R1@v` then `R2@v` creates a C at `v` while keeping `A_v=1`; `R5@v` also creates C at `v`). No fresh structure is supplied. Active-A deletion is repairable in many but **not all** maximal continuations: a neighbor can do `R1` (creating `A≥2`) and `R5` (delivering an A to the damaged site, causal cone radius 1), taking 2 events; but an adversarial continuation can consume the neighbor's surplus via `R2` before exporting, stranding the damaged site and its food. This non-uniformity is an exact negative result `[B]` and is preserved in the controls comparison.

### 3.4 Causal reach/cost exact protocol rows `[E]`/`[I]`

`ProvenanceSim` fires explicit token-level events and builds the causal DAG. **Path `P4`** with one initial `A` at site 0 and food 4 at each site: sequence `R1@0, R5 0→1, R1@1, R5 1→2, R1@2, R5 2→3`. First active-token delivery at carrier distance `d` has causal depth `2d−1`, requires `2d` events total and consumes `2d` food (`R1` and `R5` each consume one `F`): `d=1: depth 1, events 2, food 2`; `d=2: depth 3, events 4, food 4`; `d=3: depth 5, events 6, food 6`.

**Star `K_{1,3}`** with one initial `A` at center and 6 center food: colonizing three leaves sequentially also costs 6 events and 6 food; causal depth for the three leaf deliveries is `1, 3, 5` even though every leaf is at carrier distance 1. Reason: each `R5` consumes 2A at the center and leaves only one A there, so another `R1` (and its causal dependency on the previous `R5` token) is needed before the next export. Thus **low carrier diameter does not produce low causal depth**; causal reach/cost depends on the local consumptive protocol, not just graph distance. No metric/dimension claim is made from either carrier.

---

## 4. Controls `[E]`/`[I]`/`[T]`

All controls use the same state/species representation and declared profile components; each control's rule set/support is supplied `[S]`. No control rule is hidden.

| control | rules / initial support | terminal structure / org | active turnover | structural damage repair | active-A deletion repair | why it is separated |
|---|---|---|---|---|---|---|
| **Dead** | positive rules; `A=0`, `F=3` at 2 sites, no structure | 1 state, 1 run, `org_runs=0`, 0 events | none | none | none | no enabled event; organization never exists |
| **Static** | positive rules; `A=1`, supplied `D=1` at 2 sites, `F=0` | 1 state, 1 run, `Org` true initially and at terminal, 0 events | zero | `del_D`: 0/1 runs restore, min_ev=None | `del_A`: 0/1 | static persistence only: no turnover, no accumulation (`ΔS=0`), damage irreparable without remaining resource |
| **Noisy** (declared exogenous token-relabeling process; **not a rule-instance world**) | 20 seeds × 200 steps; same vocabulary and initial token counts `(n=2,m=3)`; each step one random token is relabeled to a random different species. It does not fire any declared rule, and the declared mass weight `F=1,A=1,C=1,D=2,T=3` is **not conserved** (initial mass 8; observed range 8–22, max `|Δmass|` 14). | no absorbing organization; org fraction 0.11–0.435, 4–21 transient episodes, max consecutive org spell 21 (<100) | high random flux, no invariant | random chance, not systematic; no sustained recovery | no | an exogenous relabeling null process only; its org-fraction/spell numbers are **not** a property of the positive rule class; activity without maintained/stable organization; finite seeded ensemble only |
| **Preprogrammed tower** | `T1 A+F→A+C`, `T2 2C→D`, `T3 C+D→T`; no `R5`; same initial `A=1,F=4` at 2 sites | 121 states, 59,136 runs, all terminal `Org`, terminal `S=8=M` | **zero net A flux**: A count per site constant 1; no event consumes net A or creates surplus A | `del_D`/`clear_struct`: 60/60 restore, min_ev=1 | `del_A`: **0/3** restore, min_ev=None | matches structural mass/assembly envelope and structural repair, but the supplied static catalyst A is never renewed; no active turnover, no spatial reach; active-component loss is fatal |
| **Spectator-hardened** | static skeleton + inert supplied `A=1` marker + 2 supplied spare `F` per site; rules `H1 F→C`, `H2 2C→D`, `H3 C+D→T`; `D=1` initially per site | 36 states, 180 runs, all terminal `Org`, terminal `S=8`; initial structural mass 4, increment from supplied spares 4; `Org` true from start | **zero A flux**: A count constant 1; A never appears in any rule | `del_D`/`clear_struct`: 60/60 restore, min_ev=1 using supplied spares | `del_A`: **0/180** restore, min_ev=None | passes naive structural repair only by consuming supplied replacement stock charged to the supporter budget; no autocatalytic/active maintenance, no renewal, no self-repair of the inert promoter; harmless only if the hardening stock is supplied |

**Exact control counts.** Dead: 1 state, 1 run, 0 events, `org_runs=0`. Static: 1 state, 1 run, 0 events, `org_runs=1`, `del_D` `org_runs=0`/`runs_total=1`; `min_events_to_org=None`. Tower: 121 states, 59,136 runs, `org_runs=59,136`; `del_D`: 60/60 with `min_ev=1`; `del_A`: 0/3 with `min_ev=None`; all terminal `S=8`; zero net-A-flux transitions. Hardened: 36 states, 180 runs, `org_runs=180`; `del_D`: 60/60 with `min_ev=1`; `del_A`: 0/180 with `min_ev=None`; terminal `S=8`, increment from spares 4, zero net-A-flux transitions. Noise (exogenous token relabeling, not a rule-instance world): 20 seeds, `org_fraction∈[0.11,0.435]`, `max_org_spell=21`, `seeds_with_sustained_last_half=0`, initial mass 8, observed mass range 8–22, `max_abs_mass_drift=14`, `mass_conserved=false` (exact per-seed rows in `results.json`).

**Positive active-pool fingerprint.** In the positive family, the exact transition graph has both positive and negative net total-A flux transitions (`R1` changes `ΣA` by +1; `R2` by −1; `R5` net 0), whereas tower and hardened have all transitions net-A flux 0. This is a structural signature of consumptive turnover of the active component, not a supplied static catalyst.

---

## 5. What is supplied, what is derived, and what is not claimed

**Supplied `[S]`:** carrier graph `G`; fixed rule list `ρ`; initial token multiset (one A per site + food `F=m_v` per site); the interface vocabulary `{F,A,C,D,T}`, structural basis `{C,D,T}`, and level assignment; the observation predicate `Org`; the supporter-budget and damage/mid-state conventions; control rule sets/support; the analysis enumeration order and PRNG seeds in the noise ensemble. No site-specific/module-specific rule, no designated persistent module, no global clock/scheduler, and no initial target structure (`C/D/T=0`) are supplied in the positive family.

**Derived in the positive family (exact):**
- active-component retention through consumptive turnover (`ΣA` both signs; R1/R2 counts equal `S−#R5`; no rule preserves A at fixed count);
- schedule-independent terminal structural mass `S=M` and terminal organization across every maximal run (Theorem 1);
- local structural repair of a cleared site in every maximal continuation from the mid-state (P2 4,649/4,649; C3 146,039,688/146,039,688; min 2 events), using only residual site food and local rules;
- assembly-interface diversification within the declared basis (e.g., terminal `types_present` count 1–3, max level 2–3, assembled tokens up to 5 for `P2_m5`), with multi-dimensional profile vectors varying even at fixed `S=M`;
- causal reach/cost `2d−1` causal depth and `2d` events/food on `P4`; star depth `1,3,5` showing carrier diameter is not causal closeness.

**What is not claimed / not derived:**
- no mass creation: `S = M ≤ B = n+M`; the ratio `S/B = M/(n+M)` is bounded and reflects supplied food, not free structure (`[B]`; consistent with supporter-relative accounting);
- no semantic novelty beyond the declared finite species/interface basis; two structural levels `D,T` are the only new types, thresholds `M≥2` for `D/T` presence; unbounded interface/type growth is not obtained (W11-C);
- no universal repair of total active-A loss: exact non-uniform continuation fractions (P2 55/62; C3 1,360,012/1,376,364) and adversarial stranding are preserved as a negative result;
- at terminal states `F=0`, deletion of structural mass is irreversible (no remaining resource); the repair tests above are explicitly from a mid-state with residual food `F=2` per site, not from terminal states;
- no claim that tower/hardened are the only possible preprogramming/spectator strategies; their separations are exact for the declared controls and declared supporter budgets;
- the noise control is a declared **exogenous token-relabeling process**, not a rule-instance world and not a stochastic variant of the positive rules; it does not conserve the declared mass (range 8–22, max drift 14), so its org-fraction/spell numbers are properties of that null process only and are not cited as a property of the positive rule class; it is a seeded finite ensemble, not an all-parameter theorem; no statistical-generalization claim;
- no physical, quantum, curvature, dimension, Lorentzian, agency or selection claim; low carrier diameter is not dimension; graph connectivity/transport is not physical curvature.

---

## 6. Negative results, failures and honest limits `[B]`/`[O]`

1. **Active-A deletion repair is schedule-dependent (exact negative).** From the declared mid-state, `del_A` gives `org_runs/runs = 55/62` on `P2` and `1,360,012/1,376,364` on `C3`; some terminal states restore `Org` (4/6 on P2; 15/21 on C3), and the minimum repair is 2 events (neighbor `R1` + `R5`), but adversarial maximal continuations consume the neighbor's surplus via `R2` and strand the damaged site's food. Thus the positive family does not satisfy robust-for-all-schedules repair of total active loss; it satisfies robust structural repair and *existence/partial* active repair.
2. **Terminal structural loss is irreversible without remaining resource.** Starting from terminal `F=0`, deleting structure cannot be rebuilt because mass is gone and no rule creates mass. The positive repair row is deliberately from a mid-state with residual food; a world with no residual food cannot repair structural deletion (matching the static control's failure and the general supporter-budget accounting).
3. **Finite interface/type ceiling.** The structural vocabulary `{C,D,T}` is fixed and supplied; "accumulation" is finite mass/arrangement/level within that basis, not unbounded new types or roles. Mass conservation already bounds terminal `S≤B`; W10-J's role cap is not challenged.
4. **Tower/hardened match structural mass and structural repair.** Both controls reach terminal `S=M`/`S=8` and restore `clear_struct` in all continuations (often in 1 event, faster than positive's 2). They are separated only by active turnover/renewal, active-A loss repair, initial target structure/supporter accounting, and causal reach. This is honest: a profile using only terminal structural mass or one-shot structural repair would not separate them.
5. **Exogenous noisy control occasionally satisfies the declared predicate transiently** (org fraction up to 0.435, max spell 21 of 200 steps). This control is an exogenous token-relabeling process, not a rule-instance world, and it does not conserve the declared mass (mass range 8–22, max drift 14); its numbers are properties of that external relabeling process, not of the positive rule class. Separation relies on absence of sustained/stable maintenance/recovery, not on the predicate never occurring. A different noise horizon or predicate threshold would change those finite numbers.
6. **Carrier dependence.** `P4` path reach cost `2d`/depth `2d−1` and star sequential depth `1,3,5` are for explicit token-level runs on declared carriers/protocols; other carriers, schedules, or transport rules may differ; no general causal-metric theorem is claimed.
7. **No literature search per task.** No prior-art/novelty claim is made; the construction is elementary autocatalytic/assembly chemistry on a finite graph and may overlap known reaction-network/autopoiesis ideas, which this lane did not survey by instruction.

**Unresolved `[O]`.** (i) Robust (all-schedule or fair-schedule characterized) active-component repair conditions; (ii) unbounded type/interface growth in a retaining term grammar (W11-C; budget-indexed roles, not semantic novelty at a fixed budget); (iii) carrier-class comparison and derived operational geometry beyond explicit protocols (W11-D); (iv) multi-structure endogenous coupling (W11-F); (v) whether a non-fixed low-complexity design or a non-supplied repair template can be generated without violating the finite-support accounting of W10-J; (vi) larger parameter scans beyond the exact rows (finite windows only here; Theorem 1 is symbolic all-parameter, but repair/controls are finite rows).

---

## 7. Files, commands and validation evidence

**New files only (no prior file edited, no commit):**
- `notes/computation_as_spacetime/wave11/W11-A_constructive_worlds.md` (this note)
- `experiments/computation_as_spacetime/wave11/W11_A_constructive_worlds/w11a_lab.py`
- `experiments/computation_as_spacetime/wave11/W11_A_constructive_worlds/check_w11a.py`
- `experiments/computation_as_spacetime/wave11/W11_A_constructive_worlds/test_w11a.py`
- `experiments/computation_as_spacetime/wave11/W11_A_constructive_worlds/results.json`
- `experiments/computation_as_spacetime/wave11/W11_A_constructive_worlds/README.md`

**Exact commands (repository root; also work from the lab directory):**
```bash
python3 experiments/computation_as_spacetime/wave11/W11_A_constructive_worlds/w11a_lab.py
python3 experiments/computation_as_spacetime/wave11/W11_A_constructive_worlds/check_w11a.py
python3 -m unittest -v experiments/computation_as_spacetime/wave11/W11_A_constructive_worlds/test_w11a.py
```

**Observed (post-audit rerun):** lab exit 0; `results.json` SHA-256 `4195709f25a64880df8ed3f86e57deeb3cd551e41a26d9a5931d0255da9f35c4`, canonical JSON digest `c2481a2e4db00e61df4623b3be04f6a04baa397ca6c3fd76b9c00899e9c01ed2`; deterministic re-run under `PYTHONHASHSEED=123` identical SHA-256; checker `checks_total=95 checks_passed=95` / `CHECK OK`; unittest 11/11 OK. (Pre-audit hash `81264793…` and 93-check count are superseded by the exogenous-noise mass-drift fields and two added noise checks.) `results.json` contains all exact terminal rows, control rows, repair counts, causal-reach event logs and per-seed noise rows.
