# W7-K — Cross-disciplinary operational transfer: asynchronous distributed organization without a global clock

**Program:** *Computation as Spacetime*, Wave 7, lane W7-K.
**Evidence labels:** `[P]` primary source read this pass (section/page/theorem stated); `[I]` inherited internal result read this pass; `[H]` proved/derived here; `[E]` exact finite computation in `experiments/computation_as_spacetime/wave7/W7_K_cross_disciplinary/`; `[O]` open/unresolved.

**Read this pass:** `DIRECTION.md`; `COMPUTATION_AS_SPACETIME_PROGRAM.md`; `notes/computation_as_spacetime/orientation.md`; `notes/computation_as_spacetime/wave7/WAVE7_BRIEF.md`; Wave-2 `T2_resource_forcing_geometry.md`; Wave-4 `T6_sustained_geometry_uniform_rules.md`; Wave-5 `T13_uniform_geometry_task_forcing.md`, `R14_uniform_repair_geometry.md`, `R6_repair_generativity.md`; Wave-6 `W6-C_uniform_geometry.md`, `W6-J_fresh_synthesis.md`, `SYNTHESIS_WAVE6.md`; Round-14 and Round-15 reports (self-maintenance/homeostasis context). External primary sources are in §9. Only the files listed in §8 were created; no prior file was modified; no commit.

---

## 0. Orientation record (per `AGENTS.md`, citing `DIRECTION.md`)

1. **Conceptual question from `DIRECTION.md`.** `DIRECTION.md` asks what organization is required for sustained, generative computation, and insists on separating observable behaviour/interventions, causal realization, and geometric/mathematical representation, with no primitive global clock, foliation, metric, lattice, or observer frame. This lane asks whether the program's operational apparatus transfers to a concrete *non-physical* setting: finite asynchronous distributed systems under no global clock, with local repair, observer-relative resource bounds, and explicitly separated **viability**, **selection**, and **differential persistence**.
2. **Alternatives and assumptions held open.** (i) Behaviour-indexed realization fibers `(𝔅, ℜ, R, Obs, c)` from W6-J §4.2, tested in finite asynchronous systems; (ii) a static local-repair/witness model generalizing W6-C's synchronous epoch theorem; (iii) a two-run crash/delay indistinguishability model for observer-relative viability; (iv) a toy finite deployment ecology for differential persistence; (v) static RAF/genRAF closure (Steel–Hordijk) as a biological-organization boundary, explicitly *not* a claim about real cells or evolution. No physical geometry, dimension, curvature, agency, evolutionary selection, probability over worlds, or biological conclusion is assumed or claimed. Graph topology is a supplied communication carrier, not derived spacetime; observer access and any global clock/oracle are supplied parameters.
3. **What counts as advance, boundary, or failure.** Advance: an exact transfer of the realization-fiber/observer-kernel schema to a non-physical setting, with exact finite witnesses that (a) minimal redundancy is observer-relative, (b) W6-C's threshold-2 hardening invariant survives asynchronous execution without a global clock, (c) the threshold-1 carrier attack transfers and shows single-burst viability ≠ repeated persistence, (d) a local crash-vs-delay task has an empty fiber under a local observer but nonempty under global/detector/synchronous observers, and (e) viability, selection and differential persistence are pairwise non-reducible with exact multiplicities. Boundary: no universal necessity of threshold-2 or K-blocks; no geometry; no generativity; no biological/evolutionary conclusion. Failure: presenting the finite ecology or RAF closure as a biological/agency claim, equating viability with selection or persistence, or claiming a general asynchronous impossibility beyond the declared task/class.
4. **How proxy progress is avoided.** Check counts, test counts, protocol counts and rows are audit evidence only. The load-bearing content is the exact model definitions, the observer-relative obstruction/covering statement, the clock-free threshold-2 invariant and threshold-1 counterexample, the viability/selection/persistence separation witnesses, and the explicit list of what does not transfer.
5. **Unresolved and possible redirection.** No general classification of asynchronous self-stabilizing/repair rules, no multi-bit/multi-slot observer coding theory, no general differential-persistence theory for distributed variants, no transfer to organized generativity/ULRF, and no dynamic RAF/repair version. The finite ecology is a logical witness, not a model of real deployments. Findings redirect away from reading maintenance/persistence as generativity and away from treating "selected by cost" as a dynamical result.

---

## 1. Transfer schema: behavior-indexed realization fibers in asynchronous distributed systems

### 1.1 Definitions

Fix a declared **realization class** `ℜ` of finite systems. A member is a tuple

`r = (G, (Σ_v), f, F, Sched, Clock, Obs, c)`

where `G=(V,E)` is a finite supplied communication/repair graph; `Σ_v` finite local alphabets; `f` a finite local rule or finite-state protocol; `F` a declared fault/intervention model (erasures, crash, delay, active-fault budget); `Sched` an asynchronous interleaving model; `Clock` either `none` (no global clock) or a declared supplied clock/oracle/reset; `Obs` a declared observation architecture (global view, local radius-`r` view, designated observer, or local history cutoff); and `c` a declared cost vector (cells per record bit, local arity, message/state counts, clock required). A **behavior** `b ∈ 𝔅` is an observer-relative task predicate quantified over the declared intervention schedules. Let `R ⊂ ℜ × 𝔅` be satisfaction: `(r,b) ∈ R` iff every admissible schedule in `F` produces an `Obs`-record satisfying `b`. The **realization fiber** is `ℜ_b^{≤c} = {r : (r,b)∈R, c(r)≤c}`. Then:

- **obstruction** = `ℜ_b^{≤c} = ∅` (e.g. no local protocol at the declared budget satisfies the task);
- **necessity/forcing** = a property is constant on the fiber; non-forcing = two realizations in the fiber differ on it;
- **recoverability** = a target factors through `Obs` on the fiber (kernel criterion, W2-T2 §5.2, W6-J §4.2 `[I]`);
- **viability** = nonemptiness of the fiber at the declared budget and task semantics. It is a logical/membership fact, not a choice and not a dynamical outcome;
- **selection** = a declared rule `S` far outside `R`, e.g. a cost/simplicity ranking restricted to a candidate set (possibly the viable set). `S` is an external criterion; viability does not imply any `S`-outcome;
- **differential persistence** = a property of a declared **dynamical model** `(V_pop, D_env, K_retain)` where `V_pop` is a finite set of variants (variation), `D_env` a declared environment/disturbance schedule, and `K_retain` a retention/inheritance/copying mechanism. A variant persists if it remains present/dominates under that dynamics. Viability and selection are static; differential persistence requires the dynamics and is environment-relative.

**No global clock** means the processes have only local atomic steps; a run is a finite sequence or partial order of local steps/message deliveries, with no shared time, no synchronized rounds, no timeouts unless a clock/synchrony/oracle is explicitly added to `Clock`/`Obs`. An observer's finite horizon or a meta-level ecology generation index is an external analysis cutoff, not a clock available to the processes.

### 1.2 Tasks, interventions and observation maps used below

- **Observer-relative static recovery (`T_recover(f,Obs)`).** One-bit record, one cell per vertex holding a symbol in `{I,0,1}`; up to `f` known erasures set cells to `⊥`; observer sees its declared view and must decode the bit.
- **`T_base`.** No faults; all declared block bits decode.
- **`T_burst3`.** Pristine start; any set of at most 3 nodes erased at once; then arbitrary local updates; blocks must never hold a wrong bit and must eventually restore block values (single-burst viability).
- **`T_rep3_async`.** Any finite asynchronous interleaving of erasures with at most 3 *concurrently* blank nodes and arbitrary local updates; blocks must never hold a wrong bit; when erasures cease and every blank node is updated (fair local repair), the state must return pristine. No global clock.
- **`T_rep3_clocked`.** Same as `T_rep3_async` but with a supplied global epoch clock: per epoch at most 3 simultaneous deletions, synchronous update of all nodes, then a supplied connector reset to `I`.
- **`T_detect_crash`.** Two processes `p,q`; `p` has a finite deterministic local machine, input “message arrived / none”; after `H` local steps (observer cutoff) `p` must output `1` iff `q` crashed before sending and `0` iff `q` sent a message that is delayed beyond the cutoff. Asynchronous model; local observer sees only `p`'s history.

---

## 2. Proposition K1 — Observer-relative recovery is a covering bound (`[H]`, `[E]`)

**Statement.** Let `G=(V,E)` be a finite graph and `O` a declared observer architecture, i.e. a set of views `{V_o ⊆ V : o∈O}`. A realization of a one-bit record is a pair `(c_0,c_1)∈{I,0,1}^V`; let `S={v : c_0(v)≠c_1(v)}` be its difference support and cost `|S|`. Erasures are known: an erasure set `D`, `|D|≤f`, replaces `v∈D` by `⊥` in both encoded states. Then a decoder for observer architecture `O` exists for every erasure set `|D|≤f` iff

`|S ∩ V_o| ≥ f+1` for every `o∈O`.

**Proof.** If `|S∩V_o|≤f`, erase exactly those differing coordinates in `V_o` (and no others needed); under both `c_0` and `c_1` the observer then sees the same erased positions and the same equal symbols on `V_o\D`, so no decoder can distinguish the two records. Conversely, if `|S∩V_o|≥f+1`, any `D` with `|D|≤f` leaves some `v∈S∩V_o` unerased; the two observations differ at `v`, so the sets of possible observations for `c_0` and `c_1` are disjoint and a decoder exists (map each achievable observation to its record value). ∎

**Consequences.** (i) **Global observer** `O={V}`: minimum `|S|=f+1`, the Singleton bound, attained by putting the bit on any `f+1` vertices. (ii) **Designated local observer** `o` with view `B`: minimum cost is `f+1` iff `|B|≥f+1`, and the support must be localized inside `B`; if `|B|≤f`, erasing the whole view makes recovery impossible regardless of total storage. (iii) **All-position radius-`r` observer** (`O={all p}`, view `B_r(p)`): minimum cost is the covering number `cov_{f+1}(G,r) = min{|S| : |S∩B_r(p)|≥f+1 ∀p}`, which may be `>f+1` or infeasible if some ball has fewer than `f+1` vertices.

**Exact finite table** (`[E]`; graphs of order 4–8, exhaustive subset enumeration; `none` = infeasible; `r=0` is `none` for every graph and `f≥1` because a one-cell view cannot contain `f+1≥2` differing cells). Values are `all-position` minimum cost:

| graph | `r=1,f=1` | `r=1,f=2` | `r=2,f=1` | `r=2,f=2` |
|---|---:|---:|---:|---:|
| `P4` | 4 | none | 2 | 4 |
| `P5` | 4 | none | 3 | 5 |
| `P6` | 5 | none | 4 | 6 |
| `P7` | 6 | none | 4 | 6 |
| `P8` | 6 | none | 4 | 6 |
| `C4` | 3 | 4 | 2 | 3 |
| `C6` | 4 | 6 | 3 | 4 |
| `C8` | 6 | 8 | 4 | 5 |
| `K4` | 2 | 3 | 2 | 3 |
| `K6` | 2 | 3 | 2 | 3 |
| `Star6` | 6 | none | 2 | 3 |
| `K33` | 4 | 5 | 2 | 3 |
| `Prism6` | 4 | 5 | 2 | 3 |

All 108 graph/radius/f rows are in `results.json["observer_bounds"]`; the global minimum is `f+1` on every row. `K33` and `Prism6` (same 6-vertex degree sequence) agree on these parameters; the table is not a graph-identification claim. The path/cycle/complete/star contrasts show that even with the same record behavior and alphabet, both the observation architecture and the supplied carrier topology change the minimal realization cost and may make the fiber empty (`P6,r=1,f=2`; any `r=0`).

**Transfer reading.** This is the W6-J fiber schema plus the observation-kernel criterion in a static distributed setting: behavior `T_recover` alone does not determine the fiber cost; `Obs` is part of the realization datum. It is the same Singleton price as W6-C's local register/cone bound (`[I]`, T13-B1/W6-C §4.2), now seen as an observer-covering bound rather than a spacetime statement.

---

## 3. Theorem K2 — Threshold-2 block hardening transfers to asynchronous repair without a global clock (`[H]`, `[E]`)

**Model.** Finite graph `G`; alphabet `Σ={⊥,I,0,1}`; a configuration assigns a symbol to each vertex; an **asynchronous step** updates one vertex using the current symbols on its closed neighbourhood (self slot distinguished, neighbour multiset symmetric); no layers, no global clock. The environment may perform `erase(v)` (set `v` to `⊥`) only while the number of currently blank (`⊥`) vertices is `<f`. There is no automatic reset; a blank remains blank until a local update changes it.

**Rule `h`** (W6-C §3.2 `[I]`): bits persist (`0→0`,`1→1`); `I→I`; a blank `⊥` with `z` zero- and `o` one-valued neighbours outputs majority (`1` if `o>z`, else `0`) when `z+o≥2`, and outputs `I` when `z+o≤1`.

**Block constraints.** Fix `f≥1`, `Δ=f+2`. Blocks are pairwise disjoint copies of `K_{f+2}`; every block vertex has at most one neighbour outside its block; every non-block vertex is adjacent to at most one block vertex; distinct blocks have graph distance `≥3` (the W6-C independent-block constraints `[I]`). Start **pristine**: block `i` uniformly `x_i∈{0,1}`, every non-block vertex `I`.

**Theorem K2.** For every finite asynchronous interleaving of erasures with at most `f` concurrently blank vertices and arbitrary local updates:
1. **Safety invariant.** Every block vertex holds `x_i` or `⊥`; every non-block vertex holds `I` or `⊥`. In particular no block cell ever holds a wrong bit and no connector ever holds a bit.
2. **Liveness under fair repair.** If erasures cease and every currently blank vertex is eventually updated, the state returns pristine (all blocks `x_i`, all non-block vertices `I`).

**Proof.** Induct over steps. Initially pristine, invariant holds with 0 blanks. Erasing a vertex within the blank budget can only replace a symbol by `⊥`, preserving the invariant and keeping total blanks `≤f`. For a local update at `v`:
- If `v` is a block vertex of block `i` and is nonblank, `h` persists its bit `x_i`.
- If `v` is a blank block vertex, it has `f+1` block neighbours inside `K_{f+2}`. Since `v` itself is blank and at most `f-1` other vertices in the entire graph can be blank, at least `(f+1)-(f-1)=2` of these block neighbours are nonblank and equal `x_i` (by invariant). Its at most one external neighbour is non-block, hence `I` or `⊥`, not a bit. Thus `z+o≥2` and all bit-valued neighbours equal `x_i`; `h` outputs `x_i`. It never outputs `⊥`.
- If `v` is a non-block vertex and is nonblank, `h` outputs `I`. If blank, it has at most one block neighbour (holding `x_i` or blank) and all other neighbours are non-block (`I` or blank by invariant), so `z+o≤1`; `h` outputs `I`.
Thus every local update preserves the invariant and never creates a blank. Moreover, updating a blank node strictly decreases the blank count by 1: a blank block vertex outputs `x_i`; a blank connector outputs `I`. With no further erasures, the blank count is a natural-number ranking that decreases at every update of a blank vertex; fairness (every blank eventually updated) therefore reaches 0 blanks, which by the invariant is exactly the pristine state. ∎

**Exact finite checks (`[E]`).**
- **Local-view closure:** exhaustive enumeration of all local views consistent with the invariant and at most `f` blanks gives `34` views (`f=1`, `K3`), `82` (`f=2`, `K4`), `168` (`f=3`, `K5`), with `0` bad outputs. A blank block cell in every allowed view outputs its block bit; a blank connector outputs `I`.
- **Global invariant-state closure:** on the two-block `K_{f+2}` + 2-connector gadget, all invariant states with at most `f` blanks are `9` (`f=1`), `56` (`f=2`), `299` (`f=3`); checking every local update from every such state gives `72`, `560`, `3588` update checks with `0` invariant/rank/blank-increase violations.
- **Explicit attack sequence on the `K5`, `f=3` gadget:** applying the same erase/update sequence that corrupts `f_rep` (below) leaves `A=11111`, `B=00000`, connectors `II`, max concurrently blank `3`.

**Scope.** This is a sufficient construction with a supplied block template and supplied `Δ=f+2`; it is not a necessity classification. Compared with W6-C Theorem 3.3, the fault model has changed from at most `f` deletions *per synchronous epoch* to at most `f` *concurrently blank* vertices under arbitrary asynchronous interleaving; the same threshold-2 invariant and carrier-proofing argument transfer, and no global clock is used. The cost is `f+2` cells per bit (one more than Singleton's `f+1`): for `f=3`, `K5` uses 5 cells per bit whereas the coding lower bound `r_2(1,3)=3` gives 4. The connector variable cannot hold a wrong bit because it sees at most one block bit.

---

## 4. Proposition K3 — The threshold-1 carrier attack transfers; a supplied global clock buys the difference (`[H]`, `[E]`)

**Rule `f_rep`** (R14/W6-C corrected deferred-blank threshold-1 rule `[I]`): bits persist; `I→I`; a blank `⊥` with no bit-valued neighbour stays `⊥`; with bit-valued neighbours it copies the majority of bit-valued neighbours (ties→0). Consider two `K4` blocks (`f=3`, `m=4`) joined by the two-connector path `A0 — w1 — w2 — B0`, pristine `A=1111`, `B=0000`, connectors `I`.

**Counterexample trace.** The following finite asynchronous campaign uses at most 3 concurrently blank vertices and updates every erased node:

| action | state `A | w1 w2 | B` |
|---|---|---|
| start | `1111 | I I | 0000` |
| erase `w2` | `1111 | I ⊥ | 0000` |
| update `w2` | `1111 | I 0 | 0000` |
| erase `w1` | `1111 | ⊥ 0 | 0000` |
| update `w1` | `1111 | 0 0 | 0000` |
| erase `A0,A1,A2` | `⊥⊥⊥1 | 0 0 | 0000` |
| update `A0` | `0⊥⊥1 | 0 0 | 0000` |
| update `A1` | `00⊥1 | 0 0 | 0000` |
| update `A2` | `0001 | 0 0 | 0000` |
| erase `A3` | `000⊥ | 0 0 | 0000` |
| update `A3` | `0000 | 0 0 | 0000` |

Max concurrently blank: `3`; all erased vertices eventually updated. Block `A` has been changed from `1111` to `0000`, so `T_rep3_async` fails for `f_rep` on `K4`; the record is lost at an observer reading `A` (or both blocks). This is the W6-C carrier-leakage mechanism `[I]` realized in an asynchronous, clock-free execution.

**Tie-break asymmetry (recorded, not overclaimed).** With pristine `A=0000`, `B=1111`, the same action sequence ends with `A=0000`, `B=1111`, `w1=0,w2=1`; the carrier at `w1` (0) agrees with `A`'s bit because the tie `0 vs 1` outputs 0, so block `A` is not corrupted. The witness is direction/tie-rule-specific; no general claim about all `f_rep` carriers or all topologies follows.

**Single-burst viability still holds.** Starting pristine and erasing any set of at most 3 nodes at once, then exploring *all* local update interleavings (`352` deletion sets; `2,290` reachable states; max `10` states per deletion set), no block vertex ever holds a wrong bit: every deleted block cell in `K4` has at least one surviving same-block neighbour holding the correct bit, all bit neighbours are correct, and one update pass fills deleted block cells; connector carriers, when created, hold an adjacent block's own bit and cannot by themselves make a block wrong. Thus `T_burst3` is viable for `f_rep`/`K4` even though `T_rep3_async` is not. This is a concrete transfer of the W6-C single-burst/repeated-fault distinction to asynchronous repair.

**Supplied-clock boundary.** Add a supplied **global epoch clock** `Lc`: per epoch at most 3 simultaneous deletions, synchronous update of all vertices, then a supplied global reset of both connectors to `I`. Exact reachable-state enumeration over all `176` per-epoch deletion sets (`|D|≤3`) from pristine, for both orientations, reaches **only** the pristine state (`1` state each; `0` bad transitions; `352` tested actions total). The carrier cannot survive the epoch boundary, so the same `f_rep`/`K4` becomes repeatedly safe in this clocked class. Thus the no-global-clock condition is load-bearing for the local hardening price: without a supplied clock/reset one needs the threshold-2/`K_{f+2}` construction (or some other rule), while with a supplied global clock/reset the cheaper threshold-1 `K4` construction suffices in this gadget. The clock/reset is an extra supplied resource, not an intrinsic process ability; this is a cost relocation, not evidence that the clock is forced.

**Model-scope warning.** These are exact results for the declared rules, active-blank fault model, and gadgets. They do not show that no asynchronous/1D bounded rule can self-repair for unbounded repeated faults; Gács's asynchronous 1D fault-tolerant self-organizing CA and self-stabilizing protocols are prior-art boundaries `[I]` (W6-C §3.2; T6 `[P]` earlier). No universal impossibility is claimed.

---

## 5. Proposition K4 — Observer-relative crash/delay obstruction and no global clock (`[H]`, `[E]`, `[P]` anchors)

**Model.** Two processes `p,q`. `q` either crashes before its first step (run `R_crash`) or takes a first step sending message `m` (run `R_delay`); messages have arbitrary finite delay. `p` is a deterministic finite local machine with `S` states and input alphabet `{0=no message, 1=m arrived}`; an observer sees only `p`'s local history up to `H` local steps (no clock/oracle). Task `T_detect_crash`: after `H` local steps output `1` iff `R_crash`, `0` iff `R_delay`.

**Obstruction.** In `R_crash` and `R_delay`, `p` can take `H` local steps before `m` is delivered; in both runs its input sequence is `0^H`. Since its transition function is deterministic and its initial state is fixed, its local state and output after `H` steps are identical in both runs. Therefore no local protocol in the class satisfies `T_detect_crash` at any finite `H`. The fiber `ℜ_{T_detect_crash}^{loc,≤(S,H)}` is empty.

**Exact enumeration (`[E]`).** Enumerating all deterministic transition tables `δ:Q×{0,1}→Q` and all output maps `out:Q→{0,1}` for `S=1,2,3` states and `H=1,2,3,5` gives `2`, `64`, `5832` protocols per `(S,H)` and `0` satisfying local protocols in every case (`results.json["observer_crash_delay"]["rows"]`).

**Observer-relative nonemptiness.** Changing `Obs`/`Clock` makes the same behavior realizable:
- **Global observer** seeing both processes' steps: output `1` iff `q` took no step; satisfies both runs.
- **Perfect failure-detector oracle** as local input bit `FD(q)` (1=crashed): output `FD(q)`; satisfies both runs.
- **Synchronous delay bound** supplied (if alive, `m` arrives by local step 1): wait one local step and output `1` iff no message; satisfies both runs.

Thus emptiness is relative to the declared observation/synchrony architecture, not to the raw behavior.

**Primary-source anchors.** FLP model p.375: processes have no synchronized clocks and "it is impossible for one process to tell whether another has died (stopped entirely) or is just running very slowly"; FLP Theorem 1 p.377: no consensus protocol is totally correct despite one fault in their asynchronous model. Lamport 1978 p.562: "the entire concept of failure is only meaningful in the context of physical time. Without physical time, there is no way to distinguish a failed process from one which is just pausing between events." Chandra–Toueg 1996 p.226: asynchronous model has no bounds on message delay, clock drift, or step time, and impossibility stems from the difficulty of determining whether a process crashed or is only "very slow"; pp.232–233 define strong/weak accuracy and the perfect failure-detector class (`P`, strong completeness + strong accuracy). Chandy–Lamport 1985 p.64: processes cannot record local states at the same instant "unless they have access to a common clock"; p.72 Theorem 1: the marker algorithm records a consistent global state (a permutation-reachable state) without a common clock. These anchors are prior art; our two-run statement is an elementary finite instance and no novelty is claimed. This local task obstruction does not deny that other asynchronous tasks are solvable with crash budgets: Attiya–Bar-Noy–Dolev 1995 p.134 Theorem 4.9 emulates atomic registers with at most `floor((n-1)/2)` processor failures using majority quorums.

---

## 6. Proposition K5 — Viability, selection and differential persistence separate in finite models (`[H]`, `[E]`)

**Variants and cost.** `Z`: one persist-only cell per bit (`K1`); `L`: `f_rep` on `K4` blocks + inert connectors (clock-free); `H`: `h` on `K5` blocks + inert connectors (clock-free); `Lc`: `f_rep` on `K4` + supplied global epoch/reset (clocked). Costs are `(cells_per_bit, arity, clock)`.

**Viability table** (backed by §3–§4 and the trivial `Z` check; `n/a` = not in the clock-free class):

| variant | cost | `T_base` | `T_burst3` clock-free | `T_rep3_async` clock-free | `T_rep3_clocked` epoch |
|---|---|---:|---:|---:|---:|
| `Z` | (1, 1, no) | yes | no | no | no |
| `L` | (4, 5, no) | yes | yes | no | no |
| `H` | (5, 6, no) | yes | yes | yes | yes |
| `Lc` | (4, 5, clock) | yes | n/a | n/a | yes |

**Selection.** Define `S_cost_on_T_burst3_clockfree` over the viable clock-free set `{L,H}` by lexicographic `(clock_required, cells_per_bit, arity)`: ranking `[L,H]`, selected `L` uniquely. Define `S_cost_all_variants_ignoring_viability`: over `{Z,L,H,Lc}`, selects `Z` (cheapest, but not viable for `T_burst3`). Selection is a declared criterion on a declared candidate set; it is not implied by viability, nor does it invoke any dynamics.

**Differential persistence (declared toy ecology).** `6` cyclic sites, each occupied by a variant `L` or `H` (or empty). Each analysis generation every occupied site is attacked with a declared disturbance:
- `burst`: single-burst attack; both `L` and `H` survive (exact §3–§4 and §4 single-burst result).
- `carrier`: carrier-ascent campaign; `L` fails (block `A` corrupted), `H` survives (invariant).
Failed sites are recolonized by copying the left surviving neighbour's variant, else right, else empty; no mutation; the generation index is an external analysis index, not a process clock. Exact results (`results.json["viability_selection_persistence"]["ecology_results"]`):

| environment | initial | final counts after 8 generations | first stable comparison (`converged_by_generation`) |
|---|---|---|---|
| `E_burst` | `L^6` | 6 L, 0 H, 0 empty | 2 |
| `E_burst` | `H^6` | 0 L, 6 H, 0 empty | 2 |
| `E_burst` | one H seed | 1 H, 5 L, 0 empty | 2 |
| `E_carrier_all` | `L^6` | 0 L, 0 H, 6 empty | 2 (extinct at gen 1) |
| `E_carrier_all` | `H^6` | 0 L, 6 H, 0 empty | 2 |
| `E_carrier_all` | one H seed | 0 L, 6 H, 0 empty | 4 (all H at gen 3) |
| `E_carrier_site0_only` | `L^6` | 6 L, 0 H, 0 empty | 2 |
| `E_carrier_site0_only` | one H seed | 1 H, 5 L, 0 empty | 2 |

**Separation statements (exact witnesses).**
1. *Viability ≠ selection:* `{L,H}` are both viable for `T_burst3`, yet `S_cost` selects `L` uniquely; `S_cost_all` selects non-viable `Z`.
2. *Selection ≠ differential persistence:* the uniquely selected `L` population goes extinct under `E_carrier_all`, while unselected `H` persists; a mixed population with one `H` seed converges to all `H`.
3. *Persistence is environment-relative:* `L` persists under `E_burst` and under `E_carrier_site0_only` (only site 0 attacked), but dies under `E_carrier_all`; no variant has an environment-free "most persistent" status.
4. *Viability is task/budget-relative:* `Z` is viable for `T_base` but not `T_burst3`; `L` is viable for `T_burst3` but not `T_rep3_async`; only `H` is viable for `T_rep3_async` in the clock-free class; supplying a clock changes `Lc`'s status in the clocked epoch task.

**Caveats.** The ecology is a declared finite toy model of variation + copying retention + scripted disturbance, not a biological, evolutionary, agency, or real-deployment claim; it has no mutation/reproduction and no probability distribution. It establishes a logical non-implication among the three notions in finite models, not a theorem about actual systems. The external analysis generation index does not give the protocols a clock.

---

## 7. Biological-organization boundary: static RAF closure is not generativity (`[P]`, `[E]`)

Steel and Hordijk define a catalytic reaction system (CRS) `Q=(X,𝓡,C,F)`: molecule types `X`, reactions with reactant/product/catalyst sets, and food set `F`. A nonempty `R'⊆𝓡` is a **RAF** if it is F-generated (each reaction's reactants are in the closure `cl_{R'}(F)`, the least set containing `F` and closed under products of reactions in `R'` whose reactants are present) and reflexively autocatalytic (each reaction has a catalyst in `cl_{R'}(F)`). `Q|Y` deletes reactions with a reactant not in `Y` and expands food to `Y`. A RAF `R'` is a **genRAF** if there is a sequence `R_1,…,R_k=R'` with `R_1` the closure in `Q` of a RAF of `Q|F`, and each `R_i` (`i>1`) the closure in `Q` of a RAF of `Q|(F∪π(R_{i-1}))`, where `π(R_{i-1})` are all products of reactions in `R_{i-1}`. Steel–Hordijk Theorem 2(i): `Q` contains a genRAF iff the first-stage `Q|F` has a RAF, in which case the iterative construction gives the unique maximal genRAF containing every genRAF; Theorem 2(iv) gives polynomial-time checks. They also record an example where the full maxRAF is not generative while a smaller closed RAF is generative (binary polymer CRS, §3). `[P]` (Steel–Hordijk 2018, §1.1, §3, Theorem 2).

**Exact tiny declared CRS (`[E]`; this lane's finite illustration, not a claim of biochemical realism).**
- `CRS_neg`: `F={f}`; `r1: {f}→{p1}` catalysed by `p2`; `r2: {p1}→{p2}` catalysed by `p1`. Exact enumeration over all nonempty reaction subsets: the only RAF is `{r1,r2}` (the maxRAF). `Q|F` retains only `r1` (since `r2`'s reactant `p1∉F`); `{r1}` is not a RAF of `Q|F` because its catalyst `p2` is not generated. Hence `Q|F` has no RAF and no genRAF exists. `max_raf={r1,r2}`, `max_genraf=None`.
- `CRS_pos`: add `r0: {f}→{p0}` catalysed by `f`, and let `r1` also be catalysed by `p0`. Exact RAFs: `{r0}`, `{r0,r1}`, `{r1,r2}`, `{r0,r1,r2}`; `Q|F` RAFs: `{r0}`, `{r0,r1}`; max genRAF `{r0,r1,r2}` (stages: `Q|F` maxRAF `{r0,r1}`, closure products `{f,p0,p1}`; then `Q|(F∪{p0,p1})` maxRAF `{r0,r1,r2}`, closure `{f,p0,p1,p2}`; stable).

**Boundary statement.** In this declared static closure model, viability as self-maintenance (RAF existence/maxRAF) does not imply generative closure (genRAF existence); a selection rule "choose the maximum RAF" can select a non-generative organization (in `CRS_neg` the unique maxRAF is non-generative; in the Steel–Hordijk polymer example a smaller closed RAF is generative while the maxRAF is not). Static closure has no damage/repair/intervention dynamics and says nothing about differential persistence. This is a mathematical boundary for a declared finite CRS; no claim is made about actual cells, origins of life, or biological selection. It reinforces the distributed-systems warning: maintenance/closure is not generativity.

---

## 8. What transfers and what does not

### 8.1 Transfers (`[H]`/`[E]`, conditional on the declared finite models)

1. **Behavior-indexed realization-fiber schema.** The W6-J §4.2 object `(𝔅, ℜ, R, Obs, c)` transfers cleanly to finite asynchronous distributed systems: obstruction = empty fiber at budget/task/observer; necessity = constancy on fiber; recoverability = factorization through `Obs`. The observer architecture, fault model, and cost vector are part of the datum, not derived from behavior.
2. **Observer-relative resource bounds.** Proposition K1 gives an exact covering condition: global observer needs `f+1` cells; a designated observer needs the same `f+1` cells localized in its view; all-position local observers need the covering number and may make the fiber empty when a ball has `<f+1` cells. Behavior alone does not fix minimal redundancy.
3. **Single-burst viability vs repeated-fault persistence.** The W6-C distinction transfers: `f_rep`/`K4` is viable for single-burst `T_burst3` but fails `T_rep3_async` by carrier ascent; `h`/`K5` satisfies the asynchronous threshold-2 invariant with no global clock.
4. **No-global-clock obstruction and observer relativity.** The local crash/delay detection task is impossible at any finite local horizon for a local observer, while a global observer, failure-detector oracle, or supplied synchrony bound makes it viable. This matches the program's discipline that local commitment/dependency without a global clock is the default, and additional synchrony/oracle data is supplied.
5. **Viability / selection / differential persistence separation.** Exact finite witnesses show: viability never selects; a cost selection rule can pick a variant that dies under a declared disturbance; differential persistence requires variation, retention/copying, and an environment; persistence rankings are environment-relative.
6. **Static closure ≠ generativity.** The RAF/genRAF exact finite boundary transfers the distinction between maintenance closure and generative construction (prior art Steel–Hordijk), without making biological claims.

### 8.2 Does not transfer (and is not claimed)

1. **No spacetime geometry, dimension, curvature or physical lift.** The graph is a supplied communication/repair carrier. The covering numbers, diameters, or block sizes are not derived geometry; no low-diameter/dimension identification, no physical interpretation, no quantum-gravity/curvature claim.
2. **No universal necessity of threshold-2, `K_{f+2}`, or block templates.** `h`/`K5` is a sufficient local construction. Other rules, cross-block/time coding, asynchronous self-stabilization, Gács-style hierarchical repair, and different fault models exist. The erosion/corruption witness is rule- and model-specific.
3. **No global asynchronous impossibility.** Proposition K4 is one local task/observer obstruction, not a claim that asynchronous distributed computation is impossible. Majority replication and atomic register emulation under crash budgets (Attiya–Bar-Noy–Dolev Theorem 4.9, p.134) are established positive results; FLP is about consensus termination under one crash.
4. **No coding-optimal redundancy.** The block construction uses `f+2` cells per bit (`5` for `f=3`) whereas the Singleton lower bound/coding value for one bit is `f+1` (`4`); global/local coding optimality under local rules is not addressed (W6-C `[I]`).
5. **No generativity / open-ended organization.** All tasks here are static record maintenance, single-burst/repeated-fault repair, observer-relative recovery, and local crash/delay detection. Nothing constructs new organization, accumulates types, or satisfies an organized-generativity predicate; `A-cap`/`A-hist` distinctions from T13/W6-C `[I]` still apply.
6. **No biological, evolutionary, agency or selection-of-worlds claim.** The ecology is a toy declared copying model; the RAF CRS is a static mathematical closure model. No mutation/reproduction, no probability over worlds, no claim about real distributed deployments or biology. Selection is a designer cost criterion, not natural selection.
7. **No asymptotic or infinite theorem.** All lab claims are exact finite computations under caps: graphs of at most 8 vertices, two-block gadgets of at most 12 vertices, protocol states `≤3` and horizons `≤5`, 6-site ecology over 8 generations. The Theorem K2 proof is symbolic for all finite `f`, but its exhaustive checks are finite corroboration only.

---

## 9. Lab evidence, files, commands, source ledger

### 9.1 Files created (only these; no prior file modified; no commit)

- `notes/computation_as_spacetime/wave7/W7-K_cross_disciplinary_transfer.md` (this file)
- `experiments/computation_as_spacetime/wave7/W7_K_cross_disciplinary/w7k_lab.py`
- `experiments/computation_as_spacetime/wave7/W7_K_cross_disciplinary/results.json`
- `experiments/computation_as_spacetime/wave7/W7_K_cross_disciplinary/tests/test_w7k_lab.py`
- `experiments/computation_as_spacetime/wave7/W7_K_cross_disciplinary/README.md`

### 9.2 Commands run (from `/home/erikg/causal-fabric`)

```bash
PYTHONDONTWRITEBYTECODE=1 python3 experiments/computation_as_spacetime/wave7/W7_K_cross_disciplinary/w7k_lab.py
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s experiments/computation_as_spacetime/wave7/W7_K_cross_disciplinary/tests -p 'test_*.py' -v
```

Recorded results: producer `all_checks_pass: True` (15/15 checks); independent unittest suite `7` tests passed (0.210 s); `results.json` SHA-256 `a48d1cdf5b28bedc2fc92c6ab6b1049bd05d1072848d4752f2248842d0596070`; two producer runs under `PYTHONHASHSEED=1,2` byte-identical (checked inside the test suite); `w7k_lab.py` has no `random`/`time`/`datetime` imports (static scan in test). The lab is stdlib-only and deterministic (no wall-clock, no randomness, sorted traversal).

### 9.3 Exact checks in `results.json` (15/15 true)

- `observer_global_min_is_f_plus_1`, `observer_radius0_all_infeasible_f>=1`
- `h_local_invariant_ok`, `h_full_invariant_ok`
- `frep_attack_corrupts`, `h_attack_preserves`
- `frep_burst_blocks_restored`, `clocked_lc_pristine`
- `crash_delay_local_empty` (includes witness outputs)
- `raf_neg_has_no_genraf`, `raf_pos_has_genraf`
- `ecology_selected_L_extinct_under_carrier`, `ecology_H_persists_under_carrier`, `ecology_one_seed_converges_to_H`, `ecology_burst_keeps_L`

### 9.4 External source ledger

1. `[P]` M. J. Fischer, N. A. Lynch, M. S. Paterson, "Impossibility of Distributed Consensus with One Faulty Process," *Journal of the ACM* **32**(2):374–382 (April 1985), DOI 10.1145/3149.214121. PDF: https://groups.csail.mit.edu/tds/papers/Lynch/jacm85.pdf. Read extracted full text: abstract p.374; asynchronous model pp.375–376 (no synchronized clocks; "impossible for one process to tell whether another has died (stopped entirely) or is just running very slowly," p.375); Lemma 1–3 pp.377–379; **Theorem 1 p.377** ("No consensus protocol is totally correct in spite of one fault"); **Theorem 2 p.381** (protocol when no process dies during execution and strict majority alive).
2. `[P]` T. D. Chandra, S. Toueg, "Unreliable Failure Detectors for Reliable Distributed Systems," *Journal of the ACM* **43**(2):225–267 (March 1996), DOI 10.1145/226643.226647. PDF: https://cs.nyu.edu/~apanda/classes/sp26/papers/chandra-toueg.pdf. Read extracted text: abstract p.225; asynchronous model and "inherent difficulty of determining whether a process has actually crashed or is only 'very slow'" p.226; completeness/accuracy definitions pp.227, 232–233 (**Strong Accuracy** p.232; **§2.4 Perfect failure detectors = strong completeness + strong accuracy, class `P`** p.233; Figure 1 eight classes p.234); §6.2 (Theorem 6.2.3) and §6.3 (Theorem 6.3.1) were consulted only for context and are not used quantitatively. Only the model/definitions/prior-art context are used; the finite local indistinguishability proof is self-contained here.
3. `[P]` K. M. Chandy, L. Lamport, "Distributed Snapshots: Determining Global States of Distributed Systems," *ACM Transactions on Computer Systems* **3**(1):63–75 (February 1985), DOI 10.1145/214451.214456. PDF: https://lamport.azurewebsites.net/pubs/chandy.pdf. Read extracted full text: stable property definition p.64; "All processes cannot record their local states at precisely the same instant unless they have access to a common clock. We assume that processes do not share clocks or memory," p.64; model pp.65–66; marker algorithm pp.69–70; **Theorem 1 p.72** (recorded global state `S*` occurs as a global state in a permutation computation `seq'` of the underlying computation; consistent cut).
4. `[P]` L. Lamport, "Time, Clocks, and the Ordering of Events in a Distributed System," *Communications of the ACM* **21**(7):558–565 (July 1978), DOI 10.1145/359545.359563. PDF: https://lamport.azurewebsites.net/pubs/time-clocks.pdf. Read extracted full text: partial order / "happened before" definition pp.558–559; logical clocks and total ordering pp.560–561; failure statement p.562 ("Without physical time, there is no way to distinguish a failed process from one which is just pausing between events").
5. `[P]` H. Attiya, A. Bar-Noy, D. Dolev, "Sharing Memory Robustly in Message-Passing Systems," *Journal of the ACM* **42**(1):124–142 (January 1995), DOI 10.1145/200836.200869. PDF: https://groups.csail.mit.edu/tds/papers/Attiya/JACM95.pdf. Read extracted text: abstract p.124 (majority nonfaulty/connected); asynchronous model pp.128–129; **Lemma 3.1 p.131** (majority communicate, at most `2n` messages); **Theorem 4.9 p.134** (unbounded atomic single-writer multi-reader register emulator with at most `floor((n-1)/2)` processor failures, `O(n)` messages and `O(1)` time). Used only as prior-art context for positive asynchronous replication, not as a theorem about our block gadget.
6. `[P]` M. Steel, W. Hordijk, "Tractable models of self-sustaining autocatalytic networks," arXiv:1801.03953v2 (2018), https://arxiv.org/html/1801.03953v2. Read HTML sections: §1.1 CRS, RAF, closure, maxRAF/irrRAF definitions; §2.2 Theorem 1 (elementary CRS characterization, not used quantitatively); §3 genRAF definition (`Q|Y`, generating sequence), Lemma 1, **Theorem 2** (i) genRAF existence iff first-stage `Q|F` has a RAF, unique maximal genRAF containing all; (iii)/(iv) checks; and the §3 binary-polymer example where the full maxRAF is not generative while a smaller closed RAF is genRAF. Page numbers not available in HTML; section/theorem labels recorded.
7. `[I]` Internal prior notes read this pass: `W2-T2_resource_forcing_geometry.md` (observer-relative non-forcing; Thm 3.1, 3.2, 3.4; §5 ledger); `W4-T6_sustained_geometry_uniform_rules.md` (A1–A8, U1–U5); `W5-T13_uniform_geometry_task_forcing.md` (T13-B/C, E2, non-forcing; §7 open); `W5/R14_uniform_repair_geometry.md` (corrected `f_rep`, finite evidence); `W5/R6_repair_generativity.md` (repair/generativity separation); `W6-C_uniform_geometry.md` (Thm 3.3 `h/K_{f+2}` synchronous hardening, Prop 3.1 `f_rep` erosion, Thm 4.2 non-forcing, exact coding `r_2`); `W6-J_fresh_synthesis.md` §4.2 (realization fibers) and §8 reconciliation; `SYNTHESIS_WAVE6.md`; Round-14 and Round-15 reports (organizational closure and homeostasis context).

### 9.5 Residual risks and unresolved items `[O]`

1. Theorem K2 is a symbolic proof for all finite `f`, but exhaustive lab checks cover `f=1,2,3` and two-block gadgets; no larger graph or multi-block automatic verification.
2. The lab's static covering bound uses one bit cell per vertex and one-bit records; multi-bit/multi-slot/q-ary observers and exact coding-optimal local recovery are open.
3. The asynchronous crash/delay model is a minimal two-process finite machine; it is not a general theory of failure detectors, partial synchrony, or consensus. Its counts are illustrative finite enumeration of a symbolic two-run proof.
4. The ecology is a toy deterministic copying model with no mutation, no probabilities, and only two variants; it demonstrates logical separation only. A general theory of differential persistence of distributed protocols is not developed.
5. The RAF boundary is static closure only; no dynamics, damage, flows, repair, or reproduction; no biological claim.
6. No transfer to organized generativity/ULRF, no geometry forcing, no topological/dimension claims; the graph carrier and observer architecture are supplied.
7. Finite windows can mask edge cases: the observer table stops at 8 vertices, the gadgets at 12 vertices, protocols at 3 states/5 steps, ecology at 6 sites/8 generations. No asymptotic extrapolation is claimed.

*Only the five files listed in §9.1 were created; no prior file modified; no commit; no staged files. No novelty is claimed for FLP, Chandra–Toueg, Chandy–Lamport, Lamport, Attiya–Bar-Noy–Dolev, Steel–Hordijk, or standard covering/replication/coding arguments; the transfer packaging, exact finite witnesses, and explicit non-transfer ledger are the lane's contribution.*
