# W11-F — Multiple persistent structure types on a locally updated causal carrier: heterogeneous feedback, exact obstructions to a common coupling algebra/geometry, and observer-relative geometry

**Program:** *Computation as Spacetime*, Wave 11, lane W11-F.
**Evidence labels:** `[P]` primary source read this pass (page/section/equation stated); `[A]` abstract/metadata only; `[R]` bibliographic record only; `[I]` inherited from a prior internal note read this pass (not re-proved here); `[H]` proved or exact derivation here; `[E]` exact finite computation in `experiments/computation_as_spacetime/wave11/W11_F_multi_structure_coupling/` (`results.json`, independent `tests/`); `[B]` boundary/counterexample; `[D]` formulation judgment; `[O]` unresolved.

**Read this pass:** `DIRECTION.md` (in full); `AGENTS.md`; `notes/computation_as_spacetime/wave11/WAVE11_BRIEF.md`; `notes/computation_as_spacetime/wave11/ORCHESTRATION_LOG.md`; Wave-10 `W10-G_endogenous_coupling.md` (in full, E1–E6), `W10-F_intrinsic_geometry_value.md` (in full), `SYNTHESIS_WAVE10.md` (open-item excerpts), W10-G lab `w10g_lab.py`, `README.md`, `tests/test_w10g_lab.py`; Wave-9 `W9-G_dynamical_coupling.md` (principal text through Proposition G7; output truncated before the final reference pages), Wave-8 `W8-J_dynamical_geometry.md` (principal text through §6); external primary sources in §7. Only this note and the new Wave-11 lab directory of §8 were created; no prior file was modified; no commit; no staged files.

---

## 0. Orientation record (per `AGENTS.md`, citing `DIRECTION.md`)

1. **Conceptual question from `DIRECTION.md`.** Cutting direction 4 asks how causal accessibility, communication cost, operational distance and geometric/order response depend on persistent structures, and whether repeated structure-to-carrier coupling yields common laws, invariants, conservation relations or obstructions—without installing a metric, clock, physical curvature or universal-response claim. `DIRECTION.md`'s gravity/shared-geometry direction asks "whether changes in one region's organization alter the effective causal accessibility of other regions, whether this response can be defined without a supplied metric, and whether different types of persistent structures give rise to common laws of response", and flags "why diverse interacting systems might share a geometry at all". W10-G supplied one declared single-link/global-shortest-route use–decay law with a common unit profile and left the question of a **common coupling algebra across structure types** open. W11-F asks: *can a strictly locally updated causal carrier with several persistent structure types—whose local activity modifies cost, availability and accessibility and feeds back on future interaction—generate a common response/geometry across types, or is there an exact obstruction?*

2. **Alternative explanations and assumptions held open.** (i) **Local greedy token carrier (this lane):** one mobile token at a vertex; next event depends only on the token vertex's outgoing available arcs and their effective costs; no global route minimum, demand pair, scheduler or clock in the state. (ii) **Global-route carrier (W10-G):** synchronous minimum over all simple `x→y` paths; kept as the contrast class, not silently identified with (i). (iii) **Three heterogeneous persistent structure types:** `L` (load/congestion: cost-increasing, linear, capped), `F` (facilitation: cost-decreasing, linear, floored/saturating), `G` (gate/exhaustion: availability threshold, removes the arc from the local choice set). No shared state, unit, sign, update law or channel is declared as common; each type is a distinct local mechanism. (iv) **Fixed / adapting / inferred geometry:** fixed = baseline carrier, cost channels only; adapting = `G` changes the active arc set/accessibility; inferred = any declared map `I(V_R(o,t))` from a rooted local view, never an intrinsic possession of the observer. (v) **Internal / external observers:** external sees full carrier, type assignment, parameters and state; internal sees the rooted radius-`R` undirected hop ball with induced arc states and token position only when inside the ball. (vi) No primitive global clock, foliation, metric, dimension, lattice, topology, observer frame, physical substrate, curvature or quantum-gravity claim is installed; the event index `t` is external analysis bookkeeping. Graph/order structures are supplied finite representations; `DIRECTION.md`'s separation of observable behaviour/interventions, causal realization and mathematical representation is kept.

3. **What counts as conceptual advance, boundary result, or failure.** *Advance:* an explicit locally updated carrier with heterogeneous persistent types whose activity modifies cost, availability and accessibility and feeds back on future events (F1, F2); an exact finite-state halting/periodicity statement (F5.1); a positive local-Markov property at the token vertex and observer-relative geometry witnesses (F5); and a sharp conditional statement of what "common local comparison" does and does not mean (F4(e)). *Boundary/obstruction:* exact non-identifiability of `L` vs `G` from default trajectories and separation by intervention (F3); exact obstruction to any finite-additive common coupling algebra (F4(a)); matched-activity non-commensurability of three types (F4(b)); exact destruction of gradient/potential geometry by a single `L` structure (F4(c)); match-tuned (not emergent) additive cancellation (F4(d)). *Failure:* declaring a common `κ`-algebra/units and calling it emergent; stating a universal "response" or "curvature" from local cost/availability changes; identifying the supplied extended-real comparison interface with an emergent geometry; counting the `5` groups, `7` tests or finite tables as progress; treating the finite lab as an asymptotic theorem.

4. **Avoiding proxy progress.** The load-bearing content is: the local event rule and its difference from a global route law (F2); the heterogeneous feedback trajectories (F1); trajectory indistinguishability/intervention (F3); the four exact obstructions plus the thin-interface clarification (F4); observer-relative geometry and the local vs remote observer split (F5). The `5` check groups, `7` independent tests and `results.json` hashes are audit corroboration only.

5. **Unresolved questions and redirection.** (i) The local rule here is deterministic with a single token and synchronous token-step indexing; multiple tokens, asynchronous event races, stochastic choices and continuous-time variants are open. (ii) The three types are one declared finite family; whether *other* local type families can generate a nontrivial common response/geometry (e.g. a shared conserved quantity or common stationary occupation geometry) is `[O]`. (iii) F4(c) shows a single `L` structure breaks a supplied baseline gradient; whether a dynamically natural subset (e.g. matched `L`+`F` tangent pairs on every cycle, or type-blind resource conservation) restores a common potential is open. (iv) The local Markov property is one-step; multi-step internal prediction/learning from observation histories is not modelled. (v) Any physical lift would require additional axioms far beyond this finite carrier law (W8-J J6, W9-G §3, W10-G §3 disclaimers remain in force). The natural redirection is toward *local update rules with a conserved shared resource* or *multi-token asynchronous interaction*, asking whether any common response is provable there rather than declared.

---

## 1. Model: local token carrier with heterogeneous persistent structure types

### 1.1 Carrier and state

A **finite directed carrier** is `Γ=(X,L,c0)` with `X` finite nonempty, `L⊆X×X` finite with no self-loops, and `c0:L→Q_{>0}`. A finite family of persistent structure types is attached to links by a declared map `types:L→2^{{L,F,G}}` (any subset per link; a link may carry several types, and links may carry none). Declared parameters: `λ_L>0`, `λ_F>0`, `floor>0`, integer caps `C_L,C_F≥1`, and for each `G`-link `e` a threshold `K_e≥1`.

A **state** is `s=(p,a,b,w)` with token position `p∈X` and integer counters
`a_e,b_e∈{0,…,C_L}`/`{0,…,C_F}`, `w_e∈{0,…,K_e}` (counters exist for every link; only counters of declared type update). Write `types(e):=types` at `e`.

**Effective cost (cost channel, types `L`,`F`):**
\[
c_s(e):=\max\!\Big(floor,\ c_0(e)+\lambda_L a_e\,\mathbf 1[L\in types(e)]-\lambda_F b_e\,\mathbf 1[F\in types(e)]\Big).
\tag{1.1}
\]
**Availability (accessibility channel, type `G`):**
\[
e\text{ available at }s \iff G\notin types(e)\ \text{or}\ w_e<K_e.
\tag{1.2}
\]

### 1.2 Strictly local event rule

At a state `s` with token at `v=p`, let `A_s(v)` be the set of available outgoing arcs `e=(v,y)∈L`. Then:
- if `A_s(v)=∅`, the token **halts** (absorbing state; no event occurs);
- otherwise the unique next event is the tie-broken local choice
\[
e_s:=\operatorname{lex\,min}\{\,e\in A_s(v):\ c_s(e)=\min_{e'\in A_s(v)}c_s(e')\,\},
\tag{1.3}
\]
where `lex` is the fixed order on arcs `(u,v)`. The counters update **only on the traversed arc**:
\[
a_{e_s}\!\leftarrow\!\begin{cases}\min(C_L,a_{e_s}+1),&L\in types(e_s),\\ a_{e_s},&\text{else},\end{cases}
\qquad
b_{e_s}\!\leftarrow\!\begin{cases}\min(C_F,b_{e_s}+1),&F\in types(e_s),\\ b_{e_s},&\text{else},\end{cases}
\tag{1.4}
\]
\[
w_{e_s}\!\leftarrow\!\begin{cases}\min(K_{e_s},w_{e_s}+1),&G\in types(e_s),\\ w_{e_s},&\text{else},\end{cases}
\qquad p\leftarrow \text{head}(e_s).
\tag{1.5}
\]
All other counters are unchanged. **No global route minimum, demand pair `(x,y)`, global scheduler or global clock is part of the state or rule.** The event index `t=0,1,…` is an external analysis convention for successive token events, not a privileged time of the fabric. This is the operational meaning of **locally updated causal carrier** in this lane.

### 1.3 Finite state, halting/periodicity, and geometry modes

Every counter is bounded; hence the state space `Ω` is finite. Since the rule is deterministic, every trajectory either halts at a sink (no available outgoing arc) or eventually repeats a state; the transient and period are bounded by `|Ω|` (pigeonhole). No asymptotic convergence is assumed.

Three geometry modes are kept distinct:
- **Fixed carrier geometry.** `(X,L,c0)` fixed; only `L`/`F` cost-channel activity changes effective weights `c_s`; the unweighted adjacency and `G` status are unchanged.
- **Adapting carrier geometry.** `G` threshold crossings change the active arc set `A_s` (and hence active accessibilities/topology). This is declared threshold surgery on links; it is **not** curvature, dimension or a physical geometry response.
- **Inferred geometry.** For a declared radius `R≥0` and locus `o∈X`, the **internal view** `V_R(o,s)` is the rooted undirected hop ball `B_R(o)` with depths, the induced arcs (`u,v` both in `B_R(o)`), and for each induced arc its `c0`, type set, counters `a,b,w`, availability and effective cost `c_s(e)`, plus the token position if it lies in `B_R(o)` (otherwise recorded as "outside"). The **external observer** sees `(Γ, types, parameters, s)` and the full law. **Inferred geometry** is any declared map `I(V_R(o,s))`. No optimality, learning, uniqueness or intrinsicness of `I` is claimed.

### 1.4 What "common coupling algebra / common response / common geometry" means here

To make the W11-F question exact:

- A **common additive coupling algebra** (local adaptation of W9-G A7a) for a declared type family is a representation of every type's effect on every link through one finite-valued additive cost field
  \[
  c(e)=c_0(e)+\sum_{s} x_s\,\kappa_s(e),
  \tag{1.6}
  \]
  with shared activity variables `x_s`/units, finite profiles `κ_s(e)∈R`, and **no separate support/availability channel**: every arc remains in the choice set with a finite cost. Every type's state must be expressible in this common format.
- A **common response function** of a shared activity count `n` is a type-independent map `ρ(n)` (or finite tuple) claimed to give the response observable of every type at matched `n`.
- A **common effective geometry** is a common scalar field/potential on links or vertices (e.g. a gradient `c(e)=φ(head)−φ(tail)`) or a common operational distance induced by all types' effects. This is the finite, non-physical stand-in for the shared-geometry question; no curvature reading is made.

The lane does **not** assume (1.6) or any common `ρ`; it declares three heterogeneous types and asks what is forced and what is obstructed.

---

## 2. Exact results

### Theorem F1 (heterogeneous persistent feedback at one choice vertex)

**Setting:** hub carrier `X={0,1,2}`, arcs `e_1=0→1`, `r_1=1→0`, `e_2=0→2`, `r_2=2→0`, all `c0=1`; `λ_L=λ_F=1/2`, `floor=1/2`, `C_L=C_F=10`; single `G` threshold `K_{e_1}=3`; token at `0`, all counters `0`. The same carrier and initial state are used; only the type attached to `e_1` changes.

**(i) `L` on `e_1` (self-repulsion).** Departures from `0` are `e_1,e_2,e_2,e_2,…`. After the first traversal `a_{e_1}=1`, so `c(e_1)=1+1/2=3/2>1=c(e_2)`; `e_1` is never selected again. The state becomes periodic of period `2` on `{0,2}` with `a_{e_1}=1` fixed (`e_1` remains available at finite cost `3/2`).

**(ii) `F` on `e_1` (self-attraction with floor saturation).** Departures from `0` are `e_1,e_1,e_1,…`. Each traversal increments `b_{e_1}`; `c(e_1)=\max(1/2,\ 1-b/2)=1/2` for all `b≥1`; `e_1` stays strictly cheaper than `e_2` and the trajectory cycles on `{0,1}` (period `2`), with `b_{e_1}` saturating at `C_F=10`.

**(iii) `G` on `e_1`, `K_{e_1}=3` (threshold exhaustion).** Departures from `0` are `e_1,e_1,e_1,e_2,e_2,…`: after three traversals `w_{e_1}=3=K_{e_1}`, `e_1` is unavailable; thereafter the token cycles on `{0,2}` (period `2`). The gate never reopens under the declared local rule.

**(iv) `L` and `F` both on `e_1`.** With matched `λ_L=λ_F=1/2`, on every traversal both `a` and `b` increment by `1`, so
\[
c(e_1)=\max\big(1/2,\ 1+\tfrac12 a-\tfrac12 b\big)=1\quad (a=b\le 10),
\tag{2.1}
\]
and departures from `0` are `e_1,e_1,e_1,…` (ties resolved to the lex-first `e_1`). With mismatched `λ_L=1/2,\ λ_F=1/4`: `c(e_1)=1+a/4` after `a=b` traversals; after one use `c(e_1)=5/4>1=c(e_2)`, so departures are `e_1,e_2,e_2,…`.

**Proof.** Each claim is a direct evaluation of (1.1)–(1.5) at the finitely many reachable states; (i)–(iii) are verified state by state, and (iv) follows from (1.1) with `a=b=n`; the period-2 cycles are the two-state orbits `0↔2` or `0↔1` with counters fixed after transient. ∎

**Finite corroboration `[E]`** (`choice_vertex`): exact `8`-departure prefixes from `results.json`:
`L: e1,e2,e2,e2,e2,e2,e2,e2`; `F: e1×8`; `G: e1,e1,e1,e2,e2,e2,e2,e2`; `LF_matched: e1×8`; `LF_mismatched: e1,e2×7`. Final `e_1` states: `L` `a=1, c=3/2, available`; `F` `b=10, c=1/2, available`; `G` `w=3, available=false`; `LF_matched` `a=b=10, c=1, available`; `LF_mismatched` `a=b=1, c=5/4, available`.

**What this is.** Three heterogeneous local persistent structures, without a common state/unit/channel, produce three qualitatively different persistent feedback regimes on the same carrier: repulsion away from the used arc, attraction/lock-in at a floor, and terminal unavailability after a use threshold. The common tie/cancellation in `LF_matched` is a tuned coincidence of matched units (`λ_L=λ_F`), broken by mismatch. Not a claim about any physical field.

---

### Theorem F2 (local greedy trap; dynamic accessibility versus carrier reachability)

**Setting:** trap carrier `X={0,1,2,3}`, arcs `0→1` (`c0=1`), `1→0` (`c0=1`), `0→2` (`c0=2`), `2→3` (`c0=1`); `3` has no outgoing arc; token at `0`. The carrier graph has a directed path `0→2→3` of total baseline cost `3`, and no shorter `0→3` path. In the declared `L` worlds set `λ_L=2`; in the `G` world set `K_{0→1}=2`; in the `F` worlds set `λ_F=1`, `floor=1/2`.

**(i) Baseline (no structures).** At `0`, `c(0→1)=1<2=c(0→2)`, so the local rule selects `0→1`; at `1` the only arc `1→0` returns the token. Trajectory positions at event starts are `0,1,0,1,…` forever; visited set is `{0,1}`; `3` is never reached. Under a W10-G-style global demand `(0,3)` and global minimum-cost route, the selected path would instead be `0→2→3` (cost `3`).

**(ii) `L` on `0→1`, `λ_L=2`.** First traversal sets `a_{0→1}=1`, so `c(0→1)=1+2=3>2=c(0→2)`. The token returns to `0`, then selects `0→2`, then `2→3`, then halts at sink `3`. Position sequence `0,1,0,2,3`; dynamic visited set `{0,1,2,3}`.

**(iii) `G` on `0→1`, `K=2`.** The first two visits to `0` both select `0→1` (cost `1`, wear becomes `1`, then `2`; at wear `2` the arc closes). The third visit selects `0→2→3` and halts. Position sequence `0,1,0,1,0,2,3`; visited set all four vertices.

**(iv) `F` on the unused arc `0→2`, `λ_F=1`.** With zero initial counters, `b_{0→2}` stays `0` because `0→2` is never traversed; the trajectory is identical to baseline (`0,1,0,1,…`) and `3` is never reached: zero-initialised facilitation cannot bootstrap an unused alternative. If instead the initial state has `b_{0→2}(0)=2`, then `c(0→2)=\max(1/2,2-2)=1/2<1`, so the first move is `0→2`, followed by `2→3`, then halt. Position sequence `0,2,3`.

**Proof.** Direct evaluation of (1.1)–(1.3) at each listed state; the sequences are exact finite traces of the deterministic rule. ∎

**Finite corroboration `[E]`** (`local_trap`): exact traces recorded; `global_shortest_paths_0_to_3 = [[0,2,3],3]`; baseline first local choice `0→1`; visited/halting flags as above.

**Consequence.** A strictly local greedy rule need not follow a globally cheapest path even when one exists: dynamic accessibility (which vertices the trajectory actually reaches) is not transitive-closure reachability of the carrier. Local activity feedback can change dynamic accessibility in a type- and state-dependent way: `L` and `G` rescue the trap, `F` cannot bootstrap from zero but can redirect the trajectory if already active. This is the concrete sense in which activity "modifies availability/cost/accessibility and feeds back on future interaction".

---

### Theorem F3 (trajectory indistinguishability of `L` and `G`; intervention separates them)

**Setting:** hub carrier with arcs `e_1=0→1` (`c0=1`), `e_2=0→2` (`c0=2`), returns `1→0`,`2→0` (`c0=1`); token at `0`, zero counters; `L` on `e_1` with `λ_L=1/2` versus `G` on `e_1` with `K_{e_1}=3`.

**(i) Identical default departure traces.** In both worlds the departures from `0` are exactly
\[
e_1,\ e_1,\ e_1,\ e_2,\ e_2,\ e_2,\ldots
\tag{2.2}
\]
In the `L` world, after `n` uses `a_{e_1}=n` and `c(e_1)=1+n/2`; for `n=0,1,2` this is `1,3/2,2≤2` (at `n=2` the tie is resolved to `e_1`), and at `n=3` `c(e_1)=5/2>2`, so `e_2` is selected thereafter. In the `G` world, `w_{e_1}=3` after three uses closes `e_1`, so `e_2` is selected thereafter. Hence the unperturbed selected-arc traces agree identically from the declared initial state.

**(ii) Intervention at matched state.** At the state `pos=0` with three uses of `e_1` (`a_{e_1}=3` in `L`; `w_{e_1}=3` in `G`), with `e_2` present both worlds choose `e_2` (in `L` `5/2>2`; in `G` `e_1` is unavailable and `e_2` is available). Now intervene by deleting `e_2` from the carrier for the decision: in `L`, `e_1` remains available with finite effective cost `5/2`, so `e_1` is selected; in `G`, `e_1` is unavailable (`w=3=K`) and no available outgoing arc remains, so the token halts.

**Proof.** Direct evaluation of (1.1)–(1.3) at the matched state; both default traces are exact inductions from the first event. ∎

**Finite corroboration `[E]`** (`trajectory_indistinguishability`): identical `8`-departure prefixes; at `n=3` with `e_2` present both select `[0,2]`; with `e_2` removed `L` selects `[0,1]` (`effective_cost_e1=5/2`, `available=true`), `G` selects `null` (`available=false`).

**Consequence (boundary for behaviour-only inference).** No functional of the default local selected-arc trace distinguishes a finite-cost-threshold switch from an availability removal in this witness; the two worlds agree on every default decision along the trajectory. Their separation requires an intervention probing the alternative (`e_2`). Therefore a "common response law inferred from behaviour alone" is under-determined here, and any claim that distinct type channels are operationally identical or commonly representable must be indexed by the declared intervention class. This is a finite, exact analogue of W9-G A7a/G7's message (common coupling is not inferred from behaviour without declaring the coupling map), now in a local feedback setting.

---

### Theorem F4 (exact obstructions to a common coupling algebra, common response function, and common potential geometry)

**(a) Availability (`G`) is not representable by any finite-additive coupling algebra.**
Take the two-vertex carrier `X={0,1}`, arcs `e=0→1`, `r=1→0`, `c0=1`, `G` on `e` with `K_e=1`, token at `0`, zero counters. The exact trace is: select `e` (wear becomes `1`, `e` closes), select `r` (return to `0`), then halt at `0` because the unique outgoing arc `e` is unavailable. On the other hand, in any representation where `e` has a finite effective cost `c(e)∈R_{>0}` and all arcs are always in the local choice set, `e` is the unique outgoing arc at `0` and is selected whenever the token is at `0`; the trajectory never halts. Hence no finite additive cost field (1.6) reproduces the `G` response. To mimic halting one needs an infinite value/cutoff or a type-specific rule suppressing selection—i.e. exactly the availability channel that (1.6) excluded. `[H]`/`[E]` (`availability_not_finite_additive`: `G` trace `[[0,1],[1,0],null]`, halt at `0`; finite grid `c∈{1/4,1/2,1,2,4,16,100}` all select `0→1` forever).

**(b) Matched-activity non-commensurability.**
On the hub with `c0(e_1)=1`, `c0(e_2)=2`, after `n` uses of `e_1` (all `n≤3` are reachable matched-activity states along the default trajectories from zero in the respective worlds), the effective state of `e_1` is:

| `n` | `L` (`λ_L=1/2`): cost, available, selected | `F` (`λ_F=1/2`, floor `1/2`): cost, available, selected | `G` (`K=3`): cost, available, selected |
|---:|---|---|---|
| 0 | `1`, yes, `e_1` | `1`, yes, `e_1` | `1`, yes, `e_1` |
| 1 | `3/2`, yes, `e_1` | `1/2`, yes, `e_1` | `1`, yes, `e_1` |
| 2 | `2`, yes, `e_1` (tie) | `1/2`, yes, `e_1` | `1`, yes, `e_1` |
| 3 | `5/2`, yes, `e_2` | `1/2`, yes, `e_1` | unavailable, `e_2` |

At the same shared count `n=3`, the three types yield three different response values: `5/2` (available), `1/2` (available), and unavailable. No type-independent scalar response function `ρ(n)` can reproduce all three values; similarly no common monotonic sign (`L` increases unboundedly up to `C_L`; `F` decreases to a bounded floor; `G` changes support discontinuously at `K`). A common representation requires at minimum type-specific signed profile coefficients, matched units, and a separate availability channel—i.e. the heterogeneity is not removable. `[H]`/`[E]` (`matched_activity_table`, exact values above).

**(c) No common potential/gradient geometry emerges; a single `L` structure destroys a supplied baseline gradient.**
On the diamond `X={0,1,2,3}`, arcs `0→1,1→3,0→2,2→3`, all `c0=1`, the baseline effective cost field is a gradient: `φ(0)=0, φ(1)=φ(2)=1, φ(3)=2` satisfies `c_0(u→v)=φ(v)-φ(u)` on every arc, and both `0→3` path costs are `2`. Attach one `L` structure on `0→1` with activity `a_{0→1}=1`, `λ_L=1/2`: effective weights become `(3/2,1,1,1)` on `(0→1,1→3,0→2,2→3)`. The two directed `0→3` path costs are `5/2` and `2`, so no potential `φ` can satisfy all arc equations; the oriented `4`-cycle circulation is
\[
w(0{\to}1)+w(1{\to}3)-w(0{\to}2)-w(2{\to}3)=\tfrac12\ne0.
\tag{2.3}
\]
Thus even though each local update is local and the baseline carrier admits a potential representation, one persistent `L` structure produces a non-gradient effective cost field; the local type system does not preserve or force a common potential geometry. `[H]`/`[E]` (`non_gradient_witness`: baseline gradient `true` with `φ=[0,1,1,2]`; perturbed gradient `false`; path costs `[5/2,2]`; circulation `1/2`).

**(d) Common additive cancellation is a tuned special case, not an emergent law.**
On the hub with `c0(e_1)=c0(e_2)=1`, `L` and `F` both on `e_1` with matched `λ_L=λ_F=1/2` give `c(e_1)=\max(1/2,1+n/2-n/2)=1` for every `n≤C_L,C_F`, so the effective cost stays identically equal to `e_2`'s and departures are `e_1,e_1,…` (lex tie). With mismatched `λ_L=1/2, λ_F=1/4`, `c(e_1)=1+n/4`, so departures become `e_1,e_2,e_2,…`. Hence the additive common algebra of W9-G/W10-G is recovered only by declaring matched units/profiles and excluding `G`; it is a model specialisation (an instance of A7a), not a consequence of having multiple local persistent types. `[H]`/`[E]` (`matched_cancellation_table`, rows `n=0..4`).

**(e) What common structure does exist: a thin, supplied local comparison quotient.**
Declare for each state `s` and vertex `v` the extended-real local cost vector
\[
C_s(v)\in\big(R_{>0}\cup\{+\infty\}\big)^{A_s^{\mathrm{out}}(v)},\qquad
C_s(v)_e=\begin{cases}c_s(e),&e\text{ available},\\ +\infty,&e\text{ unavailable}.\end{cases}
\tag{2.4}
\]
The declared local rule (1.3) depends on all structure types only through `C_s(v)`—specifically only through the lex-first finite minimum. Therefore:
1. **All types share one local comparison interface** `C_s(v)` (plus tie-break and token vertex), supplied by the chosen rule; two states with the same selected outgoing arc at the token vertex yield identical next events.
2. This is not a derived coupling algebra: the types write to `C_s` through different channels/units/update laws (refuted as common algebra by (a)–(b)), and `C_s` can leave the finite real domain via `G` (a).
3. This is not a global potential/geometry: `C_s` need not be a gradient even when the baseline is (c), and the one-step quotient does not determine trajectories without the update law and subsequent states.

`[H]`/`[D]`; finite witness: the above worlds realize distinct `C_s` vectors that nevertheless generate the same `e_1/e_2` selection whenever the argmin agrees (e.g. `L` at `n=2` cost `2` and `G` at `n=2` cost `1` both select `e_1`; `F` at `n=3` cost `1/2` and `L` at `n=3` cost `5/2` do not).

**Synthesis of F4.** Relative to W10-G's declared single common unit profile, the heterogeneous local type family has **no common additive coupling algebra, no type-independent response function, and no forced common potential geometry**. A thin common one-step comparison representation exists only because the local choice rule was declared to use a scalar cost with an availability extension; it carries no shared dynamics or geometry.

---

### Theorem F5 (fixed / adapting / inferred geometry; internal versus external observers)

**(a) Fixed carrier geometry: cost channel changes weighted cost only.**
On `X={0,1,2}` with arcs `0→1` (`c0=1`), `0→2` (`c0=2`), `L` on `0→1` (`λ_L=1/2`): the unweighted adjacency is unchanged in all states; at `a=0` weighted `d(0,1)=1`, `d(0,2)=2`; at `a_{0→1}=1` weighted `d(0,1)=3/2` while `d(0,2)=2` is unchanged. `[E]` (`fixed_carrier_cost`).

**(b) Adapting carrier geometry: `G` threshold removes an arc; current accessibility and historical trajectory diverge.**
On the chain `X={0,1,2}`, arcs `0→1`, `1→2`, `c0=1`, `G` on `0→1` with `K=1`, token at `0`: selected trace is `0→1`, `1→2`, halt at sink `2`. After the first event `0→1` is closed. The active carrier before is `[0→1,1→2]`; after is `[1→2]`. External active-carrier reachability from `0` to `2` is `true` before and `false` after (no active directed path leaves `0`), while the dynamic visited set is `{0,1,2}`. Thus current active accessibility, adaptive topology, and the event history's visited set are distinct; a gate deletion is declared availability surgery, not physical curvature or dimension. `[H]`/`[E]` (`adapting_carrier_gate`).

**(c) Internal/external observer witness: identical radius-`1` view at a remote locus, different external weighted geometry and different future local views.**
Carrier `X={0,1,2,3}`, arcs `3→0` (`c0=2`), `3→2` (`c0=1`), `0→1` (`c0=1`), `2→1` (`c0=1`); `L` on `0→1`, `2→1`, `3→2` with `λ_L=1`; token at `3`. World A has zero initial counters; World B has `a_{3→2}(0)=2`. Then:
1. **Same remote view at `t=0`.** At `o=1`, `R=1`, the undirected ball is `B_1(1)={0,1,2}` (depth `0:1`, `1:0,2`); the induced arcs are `0→1` and `2→1`, both with zero counters and effective cost `1`. The token at `3` is outside the ball. Hence `V_1(1,A_0)=V_1(1,B_0)` exactly.
2. **Different external weighted geometry at `t=0`.** Effective costs at `t=0`: World A `(3→0,3→2,0→1,2→1)=(2,1,1,1)`, so `d(3,1)=2` via `3→2→1`; World B `(2,3,1,1)`, so `d(3,1)=3` via `3→0→1`. Same internal view, different external weighted shortest-path cost and different optimal route.
3. **Different future local states at `o`.** World A trajectory selects `3→2` (increments `a_{3→2}`), then `2→1` (increments `a_{2→1}`), then halts at `1`; World B selects `3→0`, then `0→1` (increments `a_{0→1}`), then halts at `1`. At `t=2` both tokens are at `1`, but `V_1(1,A_2)` has `a_{2→1}=1, a_{0→1}=0` whereas `V_1(1,B_2)` has `a_{0→1}=1, a_{2→1}=0`; the views differ.
4. **Inference factorization.** For any declared inference map `I`, `I(V_1(1,A_0))=I(V_1(1,B_0))` while external geometry and the future local view at `o` differ. An internal observer at `o` with `R=1` cannot predict the next local cost change at `o` from the `t=0` view alone; it lacks the token position and outside-cone activity.
5. **Positive local-Markov property at the token vertex.** At `t=0` the token is at `3`; the radius-`1` view at `3` has ball `{0,2,3}` and induced arcs `3→0,3→2` with effective costs `(2,1)` in A and `(2,3)` in B, so it determines the next selected arc exactly: `3→2` in A, `3→0` in B. In general, at the token vertex the next event depends only on the induced outgoing arc data visible in `V_1(p,s)` and the token position; the remote-observer non-determination is not caused by a hidden global route rule or demand (contrast W10-G E6), but by causal access to the token and outside-cone structure activity.

`[H]`/`[E]` (`observer_witness`).

**(d) External determinism and finite-state dichotomy.**
Given the full carrier, type assignment, parameters and initial state, the trajectory is a deterministic function of the state; the external observer determines the entire finite trace and whether it halts or eventually cycles. Internal non-determination in (c) is an access/inference limitation, not indeterminism in the law. Because `Ω` is finite, every trajectory is eventually periodic or halting (pigeonhole); no universal convergence to a fixed point or common equilibrium follows, and the lab exhibits period-2 cycles (F1, F4(d)) and absorbing halts (F2, F5(b)). `[H]`.

**Comparison table (declared finite class only):**

| mode | what varies | exact result | witness / limit |
|---|---|---|---|
| fixed carrier | `L`/`F` effective weights | weighted cost changes `1→3/2` while adjacency fixed | F5(a); no topology change |
| adapting carrier | `G` availability | active arcs `[0→1,1→2]→[1→2]`; active `0→2` reachability true→false | F5(b); threshold surgery, not curvature |
| inferred geometry | `I(V_R(o,s))` | indeterminate future local view and external distance despite identical `t=0` view | F5(c); factors through view |
| internal at token vertex | one-step choice | local radius-1 view determines next arc in A/B | F5(c)(5); one-step only |
| remote internal at `o` | future local state | cannot determine; missing token/outside-cone activity | F5(c)(1)–(4) |
| external | full state | deterministic trajectory; finite ⇒ halt or periodic | F5(d) |

---

## 3. What this advances, what it does not, and limits

**Relative to W10-G `[I]`.** W10-G declared a single-link unit profile and a **global** minimum route with demand pair; it left "whether endogenous use selects, preserves or destroys a common coupling algebra (W9-G A7a)" open. W11-F moves to a **strictly local** event rule (no global route/demand/scheduler/clock; only the traversed arc updates), introduces **multiple persistent structure types without a common coupling algebra** (`L` load/cost, `F` facilitation/cost, `G` gate/availability), and proves exact heterogeneous feedback, trapping/no-bootstrap, trajectory indistinguishability, four obstructions to common algebra/response/potential geometry, and observer-relative geometry with a positive local-Markov property at the token vertex.

**What does not advance / refuted temptations.**
1. *"A local choice rule gives a common response law across structure types."* False in the declared family: `L`, `F`, `G` have opposite signs, different ranges and different support behavior; at matched activity `n=3` the response values are `5/2`, `1/2`, unavailable (F4(b)).
2. *"Availability can be absorbed into an additive cost field."* False for finite profiles: the single-exit `G` witness halts where any finite cost keeps traversing (F4(a)); an infinite value/cutoff is the excluded availability channel.
3. *"A common potential/gradient geometry emerges from local heterogeneous coupling."* False: a baseline gradient diamond is made non-gradient by one `L` structure; circulation `1/2≠0` (F4(c)).
4. *"Additive common response is emergent."* False: matched `L+F` cancellation requires declared matched units and gives way to linear growth and switching when `λ_L≠λ_F` (F4(d)).
5. *"Passive trajectory data identifies the coupling type."* False in the exact `L` vs `G` witness: identical departure traces, separated only by deleting `e_2` (F3).
6. *"Local greedy dynamics preserves global reachability."* False: on the trap carrier the global path `0→2→3` exists but the baseline local token loops on `{0,1}`; activity feedback can rescue (`L`, `G`) or fail to bootstrap (`F` with zero initial activity) (F2).
7. *"An internal observer's view determines future local geometry."* False for a remote locus (`o=1` witness); true only for the one-step choice at the token's current vertex (F5(c)).
8. *"Threshold availability change is physical curvature / a universal medium response."* Not claimed and not established; all effects are declared finite local mechanisms on a supplied directed carrier. Low diameter is not dimension, and graph connectivity/availability changes are not curvature (`DIRECTION.md`; W8-J J5–J6; W9-G §3; W10-G §3).

**Residual limits.** (i) Deterministic single token; multiple tokens, asynchronous event races, stochastic choice and continuous-time versions are open. (ii) Exact finite computations are on small carriers (`≤4` vertices, `≤6` arcs) and a finite rational parameter set; symbolic statements (F1–F5) are elementary proofs within the declared finite-carrier model, not asymptotic theorems. (iii) The `L`/`F`/`G` family is one declared heterogeneous family; other type families could conceivably admit a shared conserved response (e.g. a common resource budget or matched tangent pairs on every cycle), left `[O]`. (iv) The local-Markov claim is one-step and assumes the observer knows the token vertex; multi-step inference/learning from time series is not modelled. (v) No physical interpretation, curvature, dimension, quantum-gravity, agency or selection claim is made.

---

## 4. External prior-art ledger (read this pass)

1. `[P]` B. Tóth, B. Vető, "Continuous time 'true' self-avoiding random walk on Z", preprint, Institute of Mathematics, Budapest University of Technology (BME), `https://math.bme.hu/~vetob/publ/stsaw/stsaw_paper100920.pdf` (17 pp., read pp.1–2). Read: §1.1 historical background, **eq. (1.1)** site-repulsion update `P(X(t+1)=x±1 | F_t, X(t)=x)=e^{-βℓ(t,x±1)}/(e^{-βℓ(t,x+1)}+e^{-βℓ(t,x-1)})` with site local time `ℓ(t,x)`; p.2 edge-repulsion (ETSAW) update rules with unoriented edge local times `ℓ̃±(t,x)`, and the statement that the true self-avoiding walk was introduced in ref. [1] (Tóth 1995) with long-memory behavior qualitatively different from diffusive random walks. Used as primary prior art that self-interacting walks with local counters and self-repulsion are a known stochastic family; our deterministic capped counter token walk with multiple types is not claimed novel on that basis.
2. `[P]` C. Sabot, P. Tarrès, "Edge-reinforced random walk, vertex-reinforced jump process and the supersymmetric hyperbolic sigma model," *Journal of the European Mathematical Society* **17** (2015), 2353–2378, DOI `10.4171/JEMS/559`; read pp.2353–2357: **eqs. (1.1)–(1.2)** definition of ERRW with edge weights `Z_n(e)=a_e+#crossings`; **Theorem 1** (ERRW = time-changed VRJP with independent `Gamma(a_e,1)` conductances); **Theorem 2(i)–(ii)** (limiting centered occupation-time density and mixture of reversible Markov chains). Used as prior art for self-attracting edge-reinforcement (opposite sign to `L` repulsion); it is a stochastic process with unbounded linearly growing weights and a known random-environment representation, whereas our `L`/`F` counters are deterministic, saturating and local; no theorem is transferred.
3. `[P]` J. Gao, "Geometric Routing in Wireless Sensor Networks," Chapter 5 in S. Misra et al. (eds.), *Guide to Wireless Sensor Networks*, Springer, 2009, pp. 113–; PDF `https://graphics.stanford.edu/courses/cs321/Private/Readings/jgao_routing.pdf`; read printed pp.117–121 (PDF pp.5–9): §5.3.1 greedy mode and **Fig. 5.3** local-minimum failure ("the packet may reach a node called a local minimum whose neighbors are all further away from the destination"), §5.3.2 recovery mode (GPSR/perimeter), §5.4.1.2 greedy embeddings and the statement that a star with 7 leaves admits no greedy embedding (citing Papadimitriou–Ratajczak). Used as prior art that local greedy routing can fail to follow existing global routes; our trap carrier is a finite deterministic instance with structure-activity feedback, not a geographical routing claim.
4. `[R]` B. Tóth, "The 'True' Self-Avoiding Walk with Bond Repulsion on Z: Limit Theorems," *Annals of Probability* **23**(4), 1523–1556 (1995); bibliographic metadata via search and cited as ref. [1] in Tóth–Vető `[P]` above; full text not fetched. Used only as the origin attribution for the true self-avoiding walk; no theorem taken.
5. `[I]` Internal sources read this pass via the notes themselves: `DIRECTION.md`; `AGENTS.md`; `WAVE11_BRIEF.md`; `W10-G_endogenous_coupling.md` (A6 law (1.1)–(1.3), E1–E6, §3 disclaimers, §6 open items); `W9-G_dynamical_coupling.md` (A1–A7, G1–G7, response functionals, gradient/Helmholtz decomposition, profile identity); `W8-J_dynamical_geometry.md` (J1–J6, fixed/adapting/inferred modes, no-curvature disclaimers); `W10-F_intrinsic_geometry_value.md` (fiber/profile classification, supplied-interface scope; context only); `SYNTHESIS_WAVE10.md` (open item 6: endogenous coupling, common coupling algebra open). Their results are cited as `[I]` and not silently rewritten.

**Prior-art / novelty statement.** Local greedy routing and local-minimum traps `[P]` Gao; self-repelling/self-attracting random walks with local edge/site counters `[P]` Tóth–Vető, Sabot–Tarrès; graph cost/availability response functionals and gradient/cycle obstructions are inherited from W8-J/W9-G/W10-G `[I]`. No novelty is claimed for these ingredients. The lane's contribution is the explicit locally updated single-token carrier with three heterogeneous persistent types and no common coupling algebra, plus the exact finite witnesses F1–F5: heterogeneous feedback regimes, local-trap rescue/no-bootstrap, `L`/`G` trajectory indistinguishability, the finite-additive availability obstruction, matched-activity non-commensurability, the baseline-gradient destruction witness, and the observer-relative geometry/local-Markov split.

---

## 5. Finite lab evidence (`[E]`)

Directory: `experiments/computation_as_spacetime/wave11/W11_F_multi_structure_coupling/`.
Producer `w11f_lab.py`: deterministic, stdlib only, exact `int`/`fractions.Fraction`, no `random`/`time`/`datetime`; writes `results.json`; top-level `checks 5/5`, `all_checks_pass=true`; `results.json` SHA-256 `7c3d935e8a26600bd0a7818ee0e6175f721f486a6342623582141c17770b9900`. Independent `tests/test_w11f_lab.py` does **not** import the producer, rebuilds the local dynamics, views and rational arithmetic from scratch (`Ran 7 tests ... OK`), and includes a rerun-determinism check under `PYTHONHASHSEED=1,2` (byte-identical).

### 5.1 Group results

| group | exact finite content | check |
|---|---|---|
| `choice_vertex` | 5 worlds on the hub: `L` departures `e1,e2×7`; `F` `e1×8`; `G` `e1×3,e2×5`; matched `LF` `e1×8`; mismatched `LF` `e1,e2×7`; final `e1` cost/availability and period-2 cycles | true |
| `local_trap` | global shortest path `[[0,2,3],3]`; baseline loops `{0,1}`; `L(λ=2)` traced `0,1,0,2,3`; `G(K=2)` traced `0,1,0,1,0,2,3`; zero-init `F` loops; init-`b=2` `F` traced `0,2,3`; halting/visited flags | true |
| `trajectory_indistinguishability` | `L`/`G` identical `8`-departure prefix; at `n=3`, `e2` present both select `[0,2]`; `e2` removed: `L` selects `[0,1]` at cost `5/2`, `G` selects `null` | true |
| `common_algebra_obstructions` | `G` halts vs finite grid never halts; matched table `n=0..3` (at `n=3`: `L 5/2`, `F 1/2`, `G` unavailable); diamond baseline gradient `φ=[0,1,1,2]` vs perturbed non-gradient, circulation `1/2`; matched/mismatched `L+F` rows `n=0..4` | true |
| `geometry_observers` | fixed `d(0,1): 1→3/2`; adapting active arcs `[0→1,1→2]→[1→2]`, active `0→2` reachability `true→false`, dynamic visited `{0,1,2}`; observer `t0` views equal, `t2` views differ, external `d(3,1)=2` vs `3`, local token view predicts next arc | true |

### 5.2 Selected exact outputs

- **`choice_vertex`:** departures from `0` (8): `L [[0,1],[0,2]×7]`, `F [[0,1]×8]`, `G [[0,1]×3,[0,2]×5]`, `LF_matched [[0,1]×8]`, `LF_mismatched [[0,1],[0,2]×7]`; final `e1` (`a,b,w,cost,available`): `L (1,0,0,3/2,true)`, `F (0,10,0,1/2,true)`, `G (0,0,3,1,false)`, `LF_matched (10,10,0,1,true)`, `LF_mismatched (1,1,0,5/4,true)`; all period `2`.
- **`local_trap`:** global shortest path `[0,2,3]` cost `3`; baseline position prefix `0,1,0,1,…` visited `[0,1]`; `L` `[0,1,0,2,3]`; `G` `[0,1,0,1,0,2,3]`; `F_zero` `[0,1,0,1,…]` visited `[0,1]`; `F_init_b2` `[0,2,3]`; all three rescue worlds halt at `3`.
- **`trajectory_indistinguishability`:** both default departures `[[0,1],[0,1],[0,1],[0,2]×5]`; matched `n=3` state: `L` `a=3, c=5/2, available, selected_with_e2=[0,2], selected_without_e2=[0,1]`; `G` `w=3, available=false, selected_with_e2=[0,2], selected_without_e2=null`.
- **`common_algebra_obstructions`:** (a) `G` trace `[[0,1],[1,0],null]`, finite grid `[1/4,1/2,1,2,4,16,100]` all select `[0,1]`; (b) table as in §2 F4(b) (`n=0..3`), at `n=3`: `L {available:true, cost:5/2, selected:[0,2]}`, `F {true, 1/2, [0,1]}`, `G {false, null, [0,2]}`; (c) baseline gradient `true`, potential `{0:0,1:1,2:1,3:2}`, perturbed weights `{0→1:3/2,0→2:1,1→3:1,2→3:1}`, gradient `false`, path costs `[5/2,2]`, circulation `1/2`; (d) matched cost `1` for `n=0..4` and selected `e1`; mismatched costs `1,5/4,3/2,7/4,2` and selected `e1` then `e2`.
- **`geometry_observers`:** fixed `d(0,1)` `1→3/2`, `d(0,2)` `2,2`; adapting selected `[[0,1],[1,2],null]`, active arcs before `[[0,1],[1,2]]`, after `[[1,2]]`, external reachable `0→2` `true→false`, dynamic visited `[0,1,2]`; observer views `o=1,R=1`: `t0` equal (`ball [0,1,2]`, induced `0→1`,`2→1` zero counters), `t2` differ (`A`: `a_{2→1}=1`; `B`: `a_{0→1}=1`); external weighted `d(3,1)` `2` (A) vs `3` (B); local token-vertex `R=1` views differ and predict next arcs `[3,2]` vs `[3,0]`.

**What the lab does not show.** No claim about infinite carriers, more than 4 vertices/6 arcs, unbounded counters, multi-token or asynchronous schedules, stochastic choices, or physical geometry/curvature is inferred. The finite traces are exact instances of the symbolic statements F1–F5, not an asymptotic classification.

---

## 6. Unresolved items and redirection

- `[O]` **Multi-token / asynchronous local interaction.** The lane uses one deterministic mobile token; whether multiple tokens with local conflicts, races or scheduling yield a shared stationary response or common resource invariant is open and is the natural next constructive question.
- `[O]` **Common response in other type families.** The obstruction is for the declared heterogeneous family `{L,F,G}` and, for (a), for any purely finite-additive cost rule without support. Whether a family with a *shared conserved resource* (e.g. matched `L`/`F` tangent pairs on every cycle, or a type-blind budget `Σ a = const`) forces a common potential/conservation relation is open.
- `[O]` **Multi-step internal inference.** F5(c) gives a one-step local-Markov property at the token vertex and non-determination for remote loci; learning the token position/outside-cone activity from a view history, or characterizing when an internal observer can reconstruct the active effective cost field, is not modelled.
- `[O]` **General finite-state dynamics of heterogeneous types.** F5(d) gives only halting-or-eventual-periodicity by finiteness; classifying the possible periods/attractors as a function of type placement, caps and thresholds is open (the lab records exact period-2 cycles only).
- **Redirection.** Do not add more species of local cost/availability rules and call their one-step comparison interface an emergent geometry; the exact obstructions F4(a)–(c) locate the boundary. Instead, ask (i) which *dynamical invariants* (conserved shared resources, stationarity of joint occupation) can be proved across heterogeneous types, (ii) whether multi-token local interaction forces any common accessibility/response at all, and (iii) whether a common geometry can ever be *derived* rather than declared, given the `L`/`G` indistinguishability and gradient-destruction witnesses.

---

## 7. Files, commands, validation

**Created (only these, Wave 11):**
- `notes/computation_as_spacetime/wave11/W11-F_multi_structure_coupling.md` (this note)
- `experiments/computation_as_spacetime/wave11/W11_F_multi_structure_coupling/w11f_lab.py`
- `experiments/computation_as_spacetime/wave11/W11_F_multi_structure_coupling/results.json`
- `experiments/computation_as_spacetime/wave11/W11_F_multi_structure_coupling/tests/test_w11f_lab.py`
- `experiments/computation_as_spacetime/wave11/W11_F_multi_structure_coupling/README.md`

**Commands run (from this isolated worktree cwd, relative paths):**
```bash
PYTHONDONTWRITEBYTECODE=1 python3 experiments/computation_as_spacetime/wave11/W11_F_multi_structure_coupling/w11f_lab.py
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s experiments/computation_as_spacetime/wave11/W11_F_multi_structure_coupling/tests -p 'test_*.py' -v
sha256sum experiments/computation_as_spacetime/wave11/W11_F_multi_structure_coupling/results.json
git status --short
```

**Recorded.** Producer `checks: 5/5`, `all_checks_pass=true`; `results.json` SHA-256 `7c3d935e8a26600bd0a7818ee0e6175f721f486a6342623582141c17770b9900`; independent suite `Ran 7 tests ... OK` (does not import producer; rebuilds dynamics/views/paths; byte-identical rerun under `PYTHONHASHSEED=1,2`); no prior file modified; no commit; no staged files (`git diff --cached --stat` empty; `git status --short` shows only the new Wave-11 directories as untracked).

**Scope statement.** Exact finite computations and elementary symbolic statements for the declared local token carrier with heterogeneous `L`/`F`/`G` persistent types only. No physical curvature, metric dimension, spatial dimension, Lorentzian structure, quantum-gravity, agency, evolutionary-selection or universal-response claim is made; no novelty is claimed over the cited self-interacting-walk/greedy-routing prior art or the inherited internal notes.
