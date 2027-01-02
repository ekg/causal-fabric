# W10-G — Endogenous structure-to-carrier coupling: use–decay dynamics, fixed points, invariants, and obstruction

**Program:** *Computation as Spacetime*, Wave 10, lane W10-G.
**Evidence labels:** `[P]` primary source read this pass (section/theorem/page stated); `[A]` abstract/metadata only; `[I]` inherited from a prior internal note read in full this pass (not re-proved here); `[H]` proved or exact derivation here; `[E]` exact finite computation in `experiments/computation_as_spacetime/wave10/W10_G_endogenous_coupling/` (`results.json`, independent `tests/`); `[B]` boundary/counterexample; `[D]` formulation/synthesis judgment; `[O]` unresolved.

**Read this pass:** `DIRECTION.md`; `notes/computation_as_spacetime/wave10/WAVE10_BRIEF.md`; Wave-9 `W9-G_dynamical_coupling.md` (A1–A7, G1–G7); Wave-8 `W8-J_dynamical_geometry.md` (J1–J6); Wave-6 `W6-C_uniform_geometry.md` (supplied-metric/A4 conventions, repair blobs); plus external sources in §7. Only this note and the new Wave-10 lab directory of §9 were created; no prior file was modified; no commit; no staged files.

---

## 0. Orientation record (per `AGENTS.md`, citing `DIRECTION.md`)

1. **Conceptual question from `DIRECTION.md`.** Cutting direction 4 asks how causal accessibility, communication cost, operational distance and order/geometric response depend on persistent structures and their activity, and whether repeated structure-to-carrier coupling yields invariants, conservation relations, fixed points or obstructions—without installing a metric, clock, physical curvature or universal-response claim. W9-G supplied one-step **kinematics** of response under A1–A7 and explicitly left **A6 (activity dynamics)** open: no law selected a history or fed activity back into future costs. W10-G asks: *what happens when a persistent structure's use endogenously modifies the carrier's costs/accessibility and thereby its own future use?* Specifically: can the feedback have exact invariants/conservation, when does it relax to a fixed point, when is relaxation impossible (cycles/collapse), and what can internal versus external observers determine?

2. **Alternative explanations and assumptions held open.** (i) **Use–decay (UD) feedback:** links are persistent structures with nonnegative activity; activity lowers/raises costs additively and used routes replenish activity while unused activity decays; cost-only (fixed carrier) versus threshold-availability (adapting carrier) versions. (ii) **Conservative/gradient subclass** (W9-G G2): path costs shift only by endpoint potentials, so the feedback cannot reroute; contrast with **non-gradient** carriers where it can. (iii) **Multiple fixed-point/limit-cycle regimes:** convergence, exact periodic orbit, absorbing collapse. (iv) **Observer split:** external observer sees full carrier, demand and law; internal observer sees a rooted radius-`R` view; inferred geometry is any `I(V_R(o))`; the declared **route-selection rule is global** (a minimum over all simple paths), so local prediction may need globally supplied inputs (demand, outside-cone topology). (v) No primitive global clock, foliation, metric, dimension, lattice, topology, observer frame, physical substrate or quantum-gravity claim is installed. The discrete step index `t` is an external update/analysis convention—the declared synchronous A6 law—not a privileged physical time; asynchronous/noisy variants are left open. Geometry is always a declared functional (topology/order, weighted shortest-path cost, acceptance/availability, rooted view), never physical curvature.

3. **What counts as conceptual advance, boundary result, or failure.** *Advance:* an explicit, non-vacuous A6 law with exact fixed-point classification (E2), a closed-form conservative relaxation theorem (E3), an exact aggregate conservation identity despite state oscillation (E1(iv)), and a sharp self-maintenance/collapse boundary (E5). *Boundary/obstruction:* exact period-2 orbit with no fixed point in the non-gradient two-route carrier (E4/E2.1); no strict Lyapunov settling in that class; absorbing disconnection and no self-repair from zero (E5); internal view at `t=0` not determining future local costs (E6). *Failure:* presenting the UD law as derived from persistence or biology; claiming universal convergence, universal response, or a physical curvature/field law; inferring asymptotic behavior from the finite rational grid; treating the declared demand and coupling as emergent.

4. **Avoiding proxy progress.** The load-bearing content is the feedback law, the exact fixed-point/no-fixed-point dichotomy, the aggregate identity, the conservative-class route invariance, the maintenance-capacity threshold, and the observer non-determination witnesses. The `7` check groups, `36`-row diamond scan, `16`-point gradient grid and `8` independent tests are audit corroboration only, not progress on the central question.

5. **Unresolved questions and redirection.** E2.1 leaves an intermediate gap window `[2η/(2−δ), 2η/δ)` where no fixed point exists but the exact 2-cycle formula fails; the dynamics there can be higher-period/rotation-like and is not classified `[O]` (finite rational probe only). Multiple demands, flow splitting, asynchronous updates, signed coupling profiles (beyond nonnegative congestion), and endogenous tuning of the coupling algebra A7a are untouched. W9-G's question of whether persistent structures *must* share one coupling algebra is not answered by declaring one; E3 shows only that within the declared conservative subclass the feedback decouples.

---

## 1. Model: use–decay endogenous coupling law (A6)

### 1.1 Carrier, demand, activity

Fix a **finite directed carrier** `Γ=(X,L,c0)`: `X` finite nonempty, `L⊆X×X` finite with no self-loops, `c0:L→R_{>0}`. Fix a **declared demand pair** `(x,y)` with `x≠y`, and let `Π(x,y)` be the finite set of simple directed `x→y` paths (each identified by its vertex tuple; `Π` may be empty). A **tie-break** is declared: the lexicographically least minimising path under the vertex-tuple ordering (fixed once and for all; the equal-cost tie class is always nonempty on a finite path set).

A **single-link persistent structure** is attached to each elementary link `e∈L` with **activity** `a_e≥0` (units chosen so `c0` and `a` are comparable). This is the declared unit-profile specialization of W9-G (1.1): `c_a(e)=c0(e)+Σ_s a_s κ_s(e)` with one structure per link, `κ_e(e')=1[e'=e]`, activities restricted to `a≥0` (so `D={a≥0}` automatically satisfies positive costs). A general-structure extension is treated in E3.

### 1.2 Update (declared synchronous step index `t=0,1,…`)

Parameters `η>0` (load increment per use), `δ∈(0,1]` (decay fraction per step). Given `a(t)≥0`:

1. **Effective cost.** `c_t(e):=c0(e)+a_e(t)`. (Fixed-carrier channel.)
2. **Route.** `P_t` is the tie-broken minimum-cost simple `x→y` path under `c_t`, or `P_t=∅` (no route) if `Π(x,y)=∅`.
3. **Usage.** `u_e(t):=1[e∈P_t]` (zero for all `e` when `P_t=∅`).
4. **Activity update.**
   \[
   a_e(t+1)=(1-\delta)\,a_e(t)+\eta\,u_e(t),\qquad e\in L.
   \tag{1.1}
   \]

Interpretation: persistent structures are maintained by the traffic that uses them (`η` per use) and decay without use (`δ`); active structures add to the cost of their own links, feeding back on tomorrow's route. This is a concrete A6 law in W9-G's sense: once `(Γ,(x,y),η,δ,a(0))` are declared, the entire history is determined, and W9-G G1 response kinematics apply at each step.

### 1.3 Availability extension (adapting carrier)

Additionally declare thresholds `θ_e≥0`, `e∈L`. At step `t` the **active carrier** is
\[
L_t:=\{e\in L:\ a_e(t)\ge\theta_e\}.
\tag{1.2}
\]
Costs `c_t(e)=c0(e)+a_e(t)` are defined on `L_t`; step 2 minimises over simple `x→y` paths **in `L_t`**; if none exists, `P_t=∅` and `u_e(t)=0` for every `e` (including inactive links). Step 4 is unchanged, so activity on inactive links decays. `θ_e=0` means link `e` is always active. This is a declared threshold channel: activity modifies **accessibility** (which elementary links exist), not merely cost.

### 1.4 Observer definitions (inherited from W9-G §1.2)

For the declared undirected view class (underlying undirected carrier, hop distance `d_hop`):
- `B_R(o):={v: d_hop(o,v)≤R}`; the **internal view** `V_R(o,t)` is the ball with hop depths, vertex labels (trivial here), and the induced directed arcs with their current weights `c_t` and activities `a_e(t)`.
- **External observer** sees `(X,L,c0,(x,y),η,δ,θ,a(t))` and the law.
- **Inferred geometry** is any declared map `I(V_R(o,t))`; no optimality/learning/intrinsicness is claimed.

The dynamics is a declared **synchronous** update with an **externally supplied global demand and rule**; it is not a local cellular rule (step 2 is a global minimum), a point used in E6.

---

## 2. Exact results

### Proposition E1 (invariant box, cost bounds, aggregate identity, non-graded failure)

**Setting:** fixed-carrier UD law (1.1), `η>0`, `δ∈(0,1]`.

**(i) Invariant box.** If `0≤a_e(0)≤η/δ` for all `e`, then `0≤a_e(t)≤η/δ` for all `e,t`. Hence `c_t(e)∈[c0(e),c0(e)+η/δ]` stays positive and bounded.

**(ii) Graded aggregate identity.** Suppose every simple `x→y` path has the same link count `ℓ` (the carrier/demand is **graded**; e.g. the diamond `0→1→3`, `0→2→3` has `ℓ=2`). Put `A_t:=Σ_{e∈L}a_e(t)`. Then
\[
A_{t+1}=(1-\delta)A_t+\eta\ell,\qquad
A_t=(1-\delta)^tA_0+\frac{\eta\ell}{\delta}\bigl(1-(1-\delta)^t\bigr).
\tag{2.1}
\]
In particular, for `δ=1`, `A_t=ηℓ` for all `t≥1`: **the total activity is conserved from the first update, independently of the selected route and even if individual activities oscillate (E4).**

**(iii) Failure off the graded class.** If paths of different lengths exist, no fixed-`ℓ` scalar recurrence holds: `A_{t+1}-(1-\delta)A_t=η|P_t|` depends on the route history. Exact witness `[E]` (`0→2` direct, `0→1→2`, unit costs, `δ=1`, `η=1`): from `a=0` the totals are `A_0,A_1,A_2,A_3=0,1,2,1`, increments `1,1,-1`—not constant.

**Proof.**
(i) Induction: `a_e(t+1)≥(1-\delta)a_e(t)≥0`; `a_e(t+1)≤(1-\delta)(η/δ)+η=η/δ` (uses `u_e≤1`).
(ii) Sum (1.1) over `e∈L`: `A_{t+1}=(1-\delta)A_t+ηΣ_e u_e(t)`; `Σ_e u_e(t)=|P_t|=ℓ` because `P_t` is a simple `x→y` path for every `t` (assuming `Π(x,y)≠∅`), independent of which path wins. Solving the scalar recurrence gives the formula.
(iii) Exact evaluation `[E]`: at `t=0` the direct path has cost `1` and the two-link path cost `2`, so the direct path is selected and `A_1=1`; at `t=1` the direct path costs `2` and the two-link path `2` (tie; lex-first `(0,1,2)` is selected), so `A_2=2`; the loaded two-link path then costs `4` versus direct `1`, so the direct path is selected again and `A_3=1`. ∎

**What this is.** An exact discrete conservation relation for a declared graded carrier: aggregate maintenance load is fixed by `(η,δ,ℓ)` even when the distribution of load and the selected route oscillate. It is not a conservation law of physics and does not imply state convergence.

---

### Theorem E2 (fixed-point classification)

**Setting:** fixed-carrier UD law, `δ∈(0,1]`, `η>0`, `Π(x,y)≠∅`.

**(a) Characterisation.** A vector `a*≥0` is a fixed point of (1.1) if and only if there exists a simple `x→y` path `P*` such that
\[
a^*=\frac{\eta}{\delta}\,\mathbf{1}_{P^*}\quad(\text{edge entry }\eta/\delta\text{ if }e\in P^*,\ 0\text{ otherwise}),
\tag{2.2}
\]
and `P*` is the tie-broken minimiser at costs `c0+(η/δ)\mathbf{1}_{P^*}`; equivalently, for every simple `x→y` path `Q`,
\[
c_0(P^*)+\frac{\eta}{\delta}|P^*|\ \le\ c_0(Q)+\frac{\eta}{\delta}|Q\cap P^*|,
\tag{2.3}
\]
with equality allowed only if `P*` wins the declared tie-break.

**(b) Consequences.** Every fixed point has entries in `{0,η/δ}` supported on a single simple path; the fixed-point set is finite (at most `|Π(x,y)|`), and existence is a combinatorial self-consistency condition on `(c0,Π,η/δ)`, not automatic.

**Proof.** If `a*=a*` under (1.1), then `δa*=ηu` where `u_e=1[e∈P*]` is the usage of the route selected at `a*`; hence (2.2) with `P*` the selected path. Substituting `a*= (η/δ)\mathbf{1}_{P*}` into the route rule gives the selection condition; `c_{a*}(Q)=c_0(Q)+(η/δ)|Q∩P*|` gives (2.3). Conversely, if `P*` is selected at `a*` and (2.2) holds, one step reproduces `a*`. ∎

**Finite corroboration `[E]`.** Four carriers checked by enumerating all simple paths, forming every candidate (2.2), and testing selection and direct invariance: `diamond_gap3` (two routes, `1` fixed point on `(0,1,3)`), `diamond_symmetric` (`0`), `graded_plus_direct` (`0`), bidirected `C4` with demand `0→2` (`0`); `all_candidates_genuine=true` in all cases.

---

### Corollary E2.1 (two-route diamond: fixed point versus exact period-2 orbit)

Let `X={0,a,b,y}`, `L={0→a,a→y,0→b,b→y}` (two edge-disjoint length-2 routes `A=(0,a,y)`, `B=(0,b,y)`), with route baseline costs `C_A<C_B`, gap `g:=C_B−C_A>0`; let all four edges share `η,δ`. Restrict to the symmetric invariant subspace `a_{0→a}=a_{a→y}=α`, `a_{0→b}=a_{b→y}=β` (e.g. equal baseline edge costs within each route). Then:

**(i) Fixed point iff `g≥2η/δ`.** For `g≥2η/δ`, `a*` with `α=η/δ, β=0` is a fixed point on route `A` (tie at `g=2η/δ` resolved to `A` if `A` is the declared lex-first route). Starting from `a=0`, route `A` remains selected and
\[
\alpha_t=\frac{\eta}{\delta}\bigl(1-(1-\delta)^t\bigr),\qquad \beta_t=0.
\tag{2.4}
\]
For `g<2η/δ` no fixed point exists (E2: `A`-loaded requires `C_A+2η/δ≤C_B`; `B`-loaded requires `C_B+2η/δ≤C_A`).

**(ii) Exact period-2 orbit for `g<2η/(2−δ)`.** Define
\[
\alpha_\pm=\frac12\Bigl(\frac{\eta}{\delta}\pm\frac{\eta}{2-\delta}\Bigr),\qquad
\beta_\pm=\frac12\Bigl(\frac{\eta}{\delta}\mp\frac{\eta}{2-\delta}\Bigr).
\tag{2.5}
\]
Then the state `(α_+,α_+,β_+,β_+)` selects `B` and maps exactly to `(α_-,α_-,β_-,β_-)`, which selects `A` and maps back. Both states have aggregate `2η/δ` and are distinct; the selected-route cost is the same at both (`[E]`: at `δ=1/2, η=1, g=0`, states `(4/3,4/3,2/3,2/3)` and `(2/3,2/3,4/3,4/3)`, route costs `10/3` each).

**(iii) Complete dichotomy at `δ=1`.** If `δ=1`, `2η/(2−δ)=2η`, so a fixed point exists iff `g≥2η`, and an exact period-2 orbit exists iff `g<2η`; in the latter case the trajectory from `a=0` lands exactly on the 2-cycle.

**Proof.** On the symmetric subspace put `α` for route-`A` per-edge load and `β` for route-`B`; route `A` is selected iff `C_A+2α≤C_B+2β`, i.e. `d:=α−β≤g/2`. Update: if `A`, `d'=(1-\delta)d+\eta`; if `B`, `d'=(1-\delta)d-\eta`. Fixed point in branch `A` requires `δd=η` so `d=η/δ≤g/2 ⇔ g≥2η/δ`; branch `B` would require `d=−η/δ>g/2≥0`, impossible. Two-branch period-2 solution solves `d_2=(1-\delta)d_1+\eta`, `d_1=(1-\delta)d_2-\eta`, giving `d_1=−η/(2-\delta)` and `d_2=+η/(2-\delta)` (unique because `(1-\delta)^2<1`); branch conditions `d_1≤g/2<d_2` reduce to `g<2η/(2-\delta)`. (2.5) is the inverse of `α+β=(η/δ)(1+(1-\delta)?)`—directly: `A`-state at selected `B` branch is `(α_+,β_+)` with `α_+−β_+=η/(2-\delta)` and `α_++β_+=η/δ`, giving (2.5) because aggregate fixed point `A_t=2η/δ`. Direct substitution verifies (2.5). At `δ=1`, `α_+=η`, `β_+=0`; from `a=0`, `A` is selected first and `d` alternates `0→η→−η→η→…` when `g<2η`. ∎

**Finite corroboration `[E]`.** Exhaustive rational scan: `δ∈{1,1/2,2/3,3/4}`, `η=1`, gaps `g∈{0,1/4,1/2,3/4,1,5/4,3/2,2,3}` (`36` rows); every row verifies E2 candidate classification, direct 2-cycle equations when `g<2η/(2−δ)`, and the graded aggregate identity (2.1). At `δ=1/2` (`η/δ=2`, `2η/(2−δ)=4/3`), the exact 2-cycle is verified at `g=0,1/4,1/2,3/4,1,5/4` and absent by formula at `g=3/2,2,3`; the grid's largest `g=3` stays below the fixed-point threshold `2η/δ=4` (the threshold is proved in (i), not inferred from the grid). For `δ<1` the map is not idempotent, so a trajectory from `0` need not land exactly on the 2-cycle in finite time (`sim_first_repeat=null` in those rows); the exact orbit is verified by `F(a_+)=a_-`, `F(a_-)=a_+` directly.

**Intermediate window `[O]`.** For `2η/(2−δ)≤g<2η/δ` there is neither a fixed point (E2.1(i)) nor the exact 2-cycle of (ii). The dynamics on `d` is a piecewise-affine contraction with threshold `g/2`; its orbit structure in this window is not classified here. `[E]` rational probes are recorded in `results.json` without convergence/periodicity claims.

---

### Theorem E3 (conservative/gradient coupling: route invariance, closed form, no switching)

**Setting:** fixed carrier `(X,L,c0)`; finite persistent structures `S` with declared profiles `κ_s:L→R` and nonnegative activities `a∈R_{\ge0}^S`, effective costs `c_a(e)=c0(e)+Σ_s a_sκ_s(e)` (W9-G (1.1)); scalar update
\[
a_s(t+1)=(1-\delta_s)a_s(t)+\alpha_s u_s(P_t),\qquad \alpha_s>0,\ \delta_s\in(0,1],
\tag{2.6}
\]
where `u_s(P)∈[0,1]` is any declared route-usage functional of the selected path (e.g. `1[P∩E_s≠∅]` for declared support `E_s`). Suppose every `κ_s` is a **gradient**: `κ_s(u→v)=φ_s(v)−φ_s(u)` for potentials `φ_s:X→R` (W9-G G2; on a carrier whose underlying undirected graph is a tree, `β_1=0`, this holds for *every* profile by W9-G G2(iii)). Suppose the trajectory stays in the admissible cost-positive domain (automatic if all `κ_s≥0`).

Then:
**(i) Route invariance.** For every `a`, every simple `x→y` path `Q` has
\[
c_a(Q)=c_0(Q)+\sum_{s}a_s\bigl(\phi_s(y)-\phi_s(x)\bigr);
\tag{2.7}
\]
the shift depends only on the endpoints, so the tie-broken selected route `P_0` is **independent of `a`** and equals the baseline route (same tie class and same tie-break). Hence `u_s(P_t)=u_s^0:=u_s(P_0)` is constant along the trajectory.

**(ii) Exact solution and fixed point.** The dynamics decouples coordinatewise:
\[
a_s(t)=(1-\delta_s)^t a_s(0)+\frac{\alpha_s u_s^0}{\delta_s}\bigl(1-(1-\delta_s)^t\bigr),
\qquad
a_s^*=\frac{\alpha_s u_s^0}{\delta_s},
\tag{2.8}
\]
with `|a_s(t)−a_s^*|≤(1-\delta_s)^t|a_s(0)−a_s^*|`. The unique fixed point is `a_s^*`, reached geometrically (exactly after one step when `δ_s=1`, from any initial condition). There is no route switching and no nontrivial periodic orbit.

**(iii) Endpoint response at stationarity.** The fixed-point cost response is additive and gauge-invariant:
\[
d_{c_{a^*}}(x,y)-d_{c_0}(x,y)=\sum_s \frac{\alpha_s u_s^0}{\delta_s}\bigl(\phi_s(y)-\phi_s(x)\bigr),
\tag{2.9}
\]
independent of the route, the baseline costs, and the additive constant in each `φ_s`.

**Proof.** (i) Telescoping `κ_s` along any path gives (2.7); a common endpoint shift leaves all path comparisons and the tie-broken argmin unchanged. (ii) Constant `u_s^0` makes (2.6) a scalar affine recurrence per structure, solved by (2.8); `0<δ_s≤1` gives the contraction bound and unique fixed point. (iii) Insert `a*` in (2.7); W9-G G2(ii) gives the shortest-path response. ∎

**Scope and consequence.** The conservative entropy/gradient class is exactly where the endogenous loop **cannot** reroute: the cost feedback is absorbed into a potential difference, so usage is frozen at baseline and the whole activity history is closed-form. This is a positive relaxation/conservation result within a declared subclass; it does not assert that real persistent structures have gradient profiles, and on carriers with cycles non-gradient profiles exist (W9-G G2(iii)). Note that for nonnegative profiles on a carrier with two distinct `x→y` paths, a gradient profile necessarily gives equal path sums (both equal `φ(y)−φ(x)`), so nontrivial routing feedback requires a non-gradient direction.

**Finite corroboration `[E]`.** Diamond with two gradient profiles `κ_s(e)=φ_s(v)−φ_s(u)` (`φ_1=(0,1,0,1)`, `φ_2=(0,0,1,1)` on vertices `(0,1,2,3)`): over all `16` activity pairs in `{0,1/4,1/2,3/4}²` both route costs equal `2+a_1+a_2` and the lex-first route `(0,1,3)` is selected; with declared usage `u=(1,0)`, `δ=1/2`, `η=1,α_s=1`, the trajectory matches (2.8) exactly (`a_1(t)=2(1-2^{-t})`, `a_2=0`) and the route remains `(0,1,3)` under endogenous costs at every step.

---

### Proposition E4 (no universal convergence or strict Lyapunov in the non-gradient class)

The witness of E2.1(ii) (`δ=1/2, η=1`, equal unit edge costs, `g=0`; or `δ=1, g<2η`) satisfies:
- no fixed point exists (E2.1(i));
- an exact period-2 orbit exists (E2.1(ii));
- the aggregate `A_t=2η/δ` is conserved once on the orbit (E1(ii)), and the chosen-route cost is equal at the two orbit states (`10/3` in the `δ=1/2` witness), so there is no strict decrease of total activity, distribution distance to a unique equilibrium, or selected-route cost; the state does not settle even though the aggregate is stationary.

Hence within the declared non-gradient UD class there is no universal "endogenous feedback relaxes to a fixed point" theorem and no universal strict Lyapunov function of the displayed observables. `[H]`/`[E]`; the period-2 equations are verified in the lab and independently in the test suite.

---

### Theorem E5 (availability thresholds: self-maintenance capacity versus absorbing collapse)

**Setting:** the availability extension of §1.3 with per-link thresholds `θ_e≥0`, demand `(x,y)`, common `η>0`, `δ∈(0,1]`.

**(i) Zero state and disconnection are absorbing.** If `a(t)=0`, then every link with `θ_e>0` is inactive; links with `θ_e=0` form the maximal always-active subcarrier `L_0`. If `L_0` has no `x→y` path, then `u(t')=0` for all `t'` and `a(t)=0` for all `t`: pure use–decay cannot self-repair from zero. More generally, if at some time `t` the active carrier `L_t` has no `x→y` path, then `u(t')=0` for all `t'≥t`, so `a_e(t')=(1-\delta)^{t'-t}a_e(t)` decays geometrically to `0` and every link whose threshold exceeds its decaying activity drops out permanently; if `L_0` is disconnected for `(x,y)`, disconnection is permanent.

**(ii) Support-capacity threshold on a maintained fixed point.** Suppose a link `e` is used by the selected route whenever the demand is routable (`e∈P_t`, so `u_e=1`); then, while routable, its activity obeys the scalar recurrence and `a_e(t)→η/δ` from any `a_e(0)`.
- If `θ_e>η/δ`, then `a_e(t)<θ_e` for all sufficiently large `t`; link `e` drops out. If `e` is a cut edge for the demand (removing it disconnects `x→y` in the remaining active carrier), the system then enters absorbing collapse (i). Thus `θ_e≤η/δ` is **necessary** for a positive self-maintaining fixed point using `e`.
- If `θ_e≤η/δ` for every link `e` on a cost-channel fixed point `P*` of E2, then `a*_e=η/δ≥θ_e` on the used links and `a*_e=0` on unused links; the active carrier contains `P*` (unused links with `θ_e>0` are simply absent), and `P*` remains the tie-broken shortest path in the resulting subcarrier because removing alternatives cannot make it non-minimal and the lex-preferred minimiser among all paths was already `P*`. Hence `a*` is a persistent self-maintaining fixed point of the combined cost/availability law. Thus `θ_e≤η/δ` on the used supports is sufficient whenever a cost-channel fixed point exists.

**Proof.** (i) If no route exists, `u=0` in (1.1) for all links, so `a(t+1)=(1-\delta)a(t)` coordinatewise; induction gives geometric decay, and active links with `θ_e>0` eventually disappear. (ii) Scalar recurrence solution `a_e(t)=η/δ+(a_e(0)-η/δ)(1-\delta)^t`; if `θ_e>η/δ` the limit is strictly below threshold, so eventually `a_e(t)<θ_e`; if `e` is a demand cut the active carrier loses all routes and (i) applies. The sufficient direction is the fixed-point check above. ∎

**Finite witness `[E]`** (`P_3: 0→1→2`, units, `η=1,δ=1/2`, capacity `η/δ=2`):
- **Collapse:** `θ=5/2>2`, `a(0)=(3,3)`. Exact trace: `t=0` activity `(3,3)`, route `(0,1,2)`; `t=1` `(5/2,5/2)`, route `(0,1,2)`; `t=2` `(9/4,9/4)<(5/2,5/2)`, both links inactive, `P_2=∅`; thereafter `a_t=(9/4)(1/2)^{t-2}` exactly (checked to `t=10`) and no route ever returns. `[E]`
- **Persistence:** `θ=1≤2`, `a(0)=(3,3)`: route `(0,1,2)` remains active at all steps and `a_t=2+2^{-t}` exactly (checked to `t=11`), converging to the self-maintaining fixed point `(2,2)`. `[E]`
- **Zero absorbing:** `θ=1`, `a(0)=(0,0)`: `P_t=∅`, `a_t=(0,0)` forever. `[E]`

**Interpretation.** Self-maintaining persistence of a link under the declared law requires the maintenance capacity `η/δ` to meet or exceed its availability threshold; otherwise the same feedback that uses the link drives activity below its own threshold and irreversibly disconnects the demand. This is a declared operational boundary, not an evolutionary selection claim.

---

### Theorem E6 (comparison of fixed / adapting / inferred geometry and internal / external observers)

**(a) Fixed carrier (cost-only).** Topology `L` and unweighted graph invariants are constant; weighted path costs and routes evolve by (1.1). Exact behaviour is classified by E2–E4: closed-form relaxation on the conservative gradient class (E3), fixed point iff (2.3) in general (E2), exact period-2 obstruction in the two-route non-gradient class (E2.1/E4). W9-G G1/G2 response functionals apply at each step: the one-step response to activity is the detour-clamp/envelope of W9-G, while the UD law selects which activity history is realized. In the lab witness (`P_3`, `δ=1/2, η=1`), the topology and route `(0,1,2)` stay fixed while the weighted path cost changes `2→4` on the first step and converges to `6` (each of the two links tends to activity `η/δ=2`); the lab's `geometry_modes` records the one-step value `2→4` (`[E]`).

**(b) Adapting carrier (threshold availability).** `L_t` changes only when an activity crosses its threshold. Exact possibilities: persistent active fixed point when `θ_e≤η/δ` on used supports and a cost-channel fixed point exists; eventual/discrete collapse to disconnected absorbing state when `θ_e>η/δ` on a demand cut (E5); no spontaneous recovery from zero. The adaptation is declared threshold surgery on elementary links; a change in connectivity/accessibility is not curvature, dimension, or a geometry response theorem (standing `DIRECTION.md`/W8-J/W9-G disclaimer).

**(c) Internal vs external observers and inferred geometry.** Let the initial state be `a(0)=0` and all displayed baselines equal where stated. Two exact finite witnesses `[E]`:

1. **Demand invisibility** (`P_3: 0→1→2`, root `o=2`, `R=2`, full view `{0,1,2}`, `a(0)=0`). At `t=0` the internal views under demand `(0,2)` and demand `(0,1)` are identical (same ball, depths, induced arc weights, activities). At `t=1`: demand `(0,2)` loads both links (`a_{0→1}=a_{1→2}=η`), demand `(0,1)` loads only `(0,1)` (`a_{0→1}=η`, `a_{1→2}=0`). Thus `V_2(2,1)` differs, and any inferred geometry `I(V_2(2,0))` is identical across the two worlds at `t=0` while future local weighted geometry differs. The internal observer cannot predict its own next local costs from the view and law alone: the declared global demand is an additional input.

2. **Outside-cone topology invisibility** (same demand `(0,5)`, carrier `0→1→2→5`, `0→3→4→5` with weights `1,1,2` and `1,1,3`; root `o=0`, `R=1`, `a(0)=0`). In the baseline, `B_1(0)={0,1,3}` and the induced arcs have weights `(0→1)=1,(0→3)=1`; adding the outside-cone arc `3→2` of weight `1/2` (endpoints at hop distance `1` and `2` from `0`; `2` remains outside `B_1(0)`) leaves the radius-1 view and its induced weights identical. Yet at `t=1`: baseline route `(0,1,2,5)` (cost `4<5`) loads `0→1`; augmented route `(0,3,2,5)` (cost `3.5<4`) loads `0→3`. The in-view activities at `t=1` differ (`(a_{0→1},a_{0→3})=(1,0)` vs `(0,1)`), so future local geometry inside `V_1(0)` is not determined by the initial internal view even with the demand known. This is the dynamic analogue of W9-G G5(ii): any `I(V_R(o,0))` factors through a view that does not determine future local states when external topology changes outside the cone.

3. **External observer determinism.** Given the full carrier, demand, parameters and law, the trajectory (including whether a fixed point exists, whether a period-2 orbit occurs, and whether collapse happens) is a deterministic function of the state; internal non-determination is an accessibility/inference limitation (global route rule + missing inputs), not an indeterminism in the declared law. If an outside-cone change does not change any route selected along the trajectory, all in-view activities stay identical; if it changes a route, as in witness 2, the global minimum transmits the influence into the cone.

**Proof.** Direct evaluations on the two finite carriers; view equality is exact (same ball, depths, induced arcs with weights and activities); one-step updates use the tie-broken route rule. `[H]`/`[E]`. ∎

**Comparison table (declared finite class only):**

| mode | what varies | exact result | obstruction/witness |
|---|---|---|---|
| fixed carrier, gradient class | activities only, route fixed | E3 closed form `(2.8)`, route invariant, unique fixed point | no switching; non-gradient needed |
| fixed carrier, non-gradient | activities and route | E2 fixed-point characterisation; E2.1/E4 period-2 | no fixed point for `g<2η/δ`; exact 2-cycle |
| adapting carrier | topology via thresholds | E5 collapse iff `θ>η/δ` on used demand-cut support; persistence iff `θ≤η/δ` + cost fixed point | absorbing zero/disconnection; no self-repair |
| inferred geometry | `I(V_R(o,t))` | E6 witnesses: identical `t=0` view/inference, different `t=1` local costs | demand and outside-cone topology not visible at `t=0` |

---

## 3. What this advances, what it does not, and limits

**Relative to W9-G `[I]`.** W9-G left A6 (dynamics) open, had only a two-step toy showing snapshot ≠ history, and had no endogenous coupling. W10-G supplies an explicit A6 law in which activity modifies costs (and, via thresholds, accessibility) and feeds back on future activity, and proves exact invariants/fixed points/no-go: invariant box (E1(i)), graded aggregate conservation (E1(ii)), off-graded failure (E1(iii)), complete fixed-point classification (E2), exact fixed/2-cycle dichotomy on the two-route diamond (E2.1), conservative-class route invariance and closed form (E3), period-2 obstruction (E4), self-maintenance capacity/collapse theorem (E5), and observer non-determination witnesses (E6). W9-G's response calculus becomes the one-step kinematics along a law-selected trajectory, rather than an external sequence of interventions.

**What does not advance / refuted temptations.**
1. *"Endogenous feedback always relaxes to an equilibrium."* False in the declared non-gradient class: exact 2-cycle with no fixed point (E2.1/E4) and no strict decrease of natural aggregate observables (E4).
2. *"Total activity is conserved generally."* False off the graded class: totals `0,1,2,1` with varying increments (E1(iii)).
3. *"Global conservation implies the state settles."* False: on the graded 2-cycle, `A_t=2η/δ` is exactly conserved while activities alternate (E1(ii)/E4).
4. *"Self-maintaining structures need no supply/capacity condition."* False in the declared availability law: `θ_e>η/δ` drives expiry and absorbing disconnection; `θ_e≤η/δ` is necessary and (with a cost fixed point) sufficient (E5).
5. *"An internal observer's view/inferred geometry determines its future local geometry."* False at `t=0` for both demand and outside-cone topology witnesses (E6); the declared dynamics is not a local cellular rule because route choice is a global minimum.
6. *"Feedback produces a universal response law or physical curvature."* Not claimed and not established. Every result is a finite declared graph/cost/update statement; availability changes are threshold surgery; no metric, dimension, curvature, field equation or selection claim is made. W8-J J5/J6 and W9-G §3 disclaimers remain in force.

**Residual limits.** (i) The finite lab uses a symmetric subspace for the two-route diamond; asymmetric initial conditions on the same carrier can produce different transients (the general fixed-point condition E2 still applies, the 2-cycle formula assumes symmetry). (ii) The exact scan is over a finite rational grid and specific carriers; no asymptotic or all-parameter claim is inferred from it—the general statements are the symbolic proofs E1–E6. (iii) The intermediate window `[2η/(2−δ),2η/δ)` is unclassified; the finite probe records no exact repeats for `δ<1` because states generically converge asymptotically to a limit/cycle rather than hitting it exactly, so the lab verifies periodic orbits directly by `F²` equations, not by observed finite repeats. (iv) The UD law is a declared choice of A6, not derived from any internal rule of real persistent structures; the route rule is global and synchronous; asynchronous, multi-demand, flow-splitting, noisy and continuous-time variants are open. (v) The model uses nonnegative congestion profiles on elementary links (unit `κ`), a small subclass of W9-G's signed/additive profiles; signed profiles can leave the positivity domain and are not covered by E1–E2 without a domain restriction. (vi) No novelty is claimed for load-dependent shortest-path routing, congestion-game potential functions (Rosenthal `[P]`), best-response cycle phenomena in player-specific congestion games (Röglin `[P]`), or adaptive-network coupling themes (Gross–Blasius `[A]`); the lane's contribution is the exact operational A6 law, its fixed-point/conservation/obstruction classification and the observer witnesses in the computation-as-spacetime carrier setting.

---

## 4. External prior-art ledger (read this pass)

1. `[P]` R. W. Rosenthal, “A class of games possessing pure-strategy Nash equilibria,” *International Journal of Game Theory* **2**(1), 65–67 (1973), DOI `10.1007/BF01737559` (PDF `https://ranger.uta.edu/~weems/NOTES6319/PAPERSONE/rosenthal1973.pdf`). Read pp. 65–67: model of players selecting subsets of factors with costs `C_k(x_k)` depending only on congestion; **Theorem** and proof constructing the potential `Φ(x)=Σ_k Σ_{y=0}^{x_k} C_k(y)`; Example 1 is road-network congestion with travel time increasing in use. Used as prior art that standard congestion games admit a potential; our UD law is *not* a potential game in general because one controller deterministically switches routes and activities persist/decay across steps (E2.1/E4 show cycles), while E3 is a declared conservative subclass.
2. `[P]` H. Röglin (author metadata also lists H. Ackermann; search result `[S]`), “On the Convergence Time of the Best Response Dynamics in Player-specific Congestion Games,” arXiv:0805.1130v1 [cs.GT], 2008, DOI `10.48550/arXiv.0805.1130`; HTML `https://arxiv.org/html/0805.1130v1` read. Read: Abstract; §1 Introduction (Milchtaich: player-specific singleton congestion games are not potential games and best-response dynamics can cycle; Rosenthal standard games have a potential; Ieong et al. convergence bounds); **Theorem 2** (trees: every best-response schedule terminates in `≤2n²` steps); §3.1 (infinite family on circles with transition-graph cycles, lower bound `Ω(n²)` for random best response). Used as prior art that cycles occur once common-cost potential structure is dropped; it concerns multi-player best-response schedules, while our deterministic single-controller use–decay map yields an exact 2-cycle on a two-route diamond with no equilibrium (E2.1/E4). No transfer of their theorems is claimed.
3. `[A]` T. Gross, B. Blasius, “Adaptive Coevolutionary Networks: A Review,” *J. R. Soc. Interface* **5**(20), 259–271 (2008), arXiv:0709.1858v2, DOI `10.1098/rsif.2007.1229`. Abstract page read: combines topological evolution of a network with dynamics on nodes; common themes of complex dynamics and robust topological self-organization from simple local rules. Used only as broad prior-art context for endogenous state–topology coupling; no theorem or quantitative claim is taken from it.
4. `[I]` Internal primary/method sources read this pass via the notes themselves: `W9-G_dynamical_coupling.md` (A1–A7, G1–G7, response functionals, gradient/Helmholtz decomposition, observer view `V_R(o)`, cycle-space dissociation); `W8-J_dynamical_geometry.md` (fixed/adapting/inferred modes, J1–J6, no-curvature disclaimers); `W6-C_uniform_geometry.md` (supplied-metric and A4 conventions, repair/hardening framing); `DIRECTION.md` (cutting direction 4 and standing constraints); `WAVE10_BRIEF.md` (lane scope/timebox/output contract). No new external physical claim is attributed to these.

---

## 5. Finite lab evidence (`[E]`)

Directory: `experiments/computation_as_spacetime/wave10/W10_G_endogenous_coupling/`.
Producer `w10g_lab.py`: deterministic, stdlib only, exact `int`/`Fraction`, no `random`/`time`/`datetime`; writes `results.json`; top-level `checks 7/7` true, `all_checks_pass=true`. Independent `tests/test_w10g_lab.py` does **not** import the producer, rebuilds carriers/paths/views/dynamics from scratch (`Ran 8 tests ... OK`), and includes a rerun-determinism check under `PYTHONHASHSEED=1,2` (byte-identical). `results.json` SHA-256 `5bf5b867548c2838ccaf32a3ab8d4b67584c67959cfc2173d1926b3de9a8bbc4`.

### 5.1 Group results

| group | exact finite content | checks |
|---|---|---|
| `diamond_two_route` | `36` `(δ,g)` rows: E2 candidate classification, direct exact 2-cycle equations, aggregate identity; `δ=1` rows show fixed iff `g≥2`, exact 2-cycle iff `g<2` | true |
| `fixed_point_classification` | `4` carriers (`diamond_gap3` `1` fixed on `A`; `diamond_symmetric` `0`; `graded_plus_direct` `0`; `c4_bidirected` `0`); every candidate verified genuine | true |
| `gradient_class` | `16`-point activity grid: both path costs `2+a_1+a_2`, route `(0,1,3)` constant; trajectory matches `a_1=2(1-2^{-t}),a_2=0`; route constant under endogenous costs | true |
| `aggregate_invariant` | `9` graded rows exact formula; `δ=1` conservation `A_t=2`; non-graded totals `[0,1,2,1]` increments `[1,1,-1]` | true |
| `availability_thresholds` | collapse `3,3→5/2→9/4(disconnect)` at `t=2` with geometric decay; persistence `2+2^{-t}` route always active; zero absorbing | true |
| `observer_witnesses` | demand witness views equal at `t=0`, activities `(1,1)` vs `(1,0)` at `t=1`; outside-cone witness ball `[0,1,3]` equal, routes `(0,1,2,5)` vs `(0,3,2,5)`, in-view activities `(1,0)` vs `(0,1)` at `t=1` | true |
| `geometry_modes` | fixed carrier route same, weighted path cost `2→4`; adapting route `[0,1,2]→None` at `t=2`; inferred `t0` view equal yet future local differs | true |

### 5.2 Selected exact outputs

- **Diamond two-route (`δ=1/2`, `η=1`, `g=0`):** exact 2-cycle per-edge states `(4/3,4/3,2/3,2/3)` and `(2/3,2/3,4/3,4/3)`; routes `B` and `A` respectively; aggregate `4=2η/δ` at both; selected-route cost `10/3` at both. `δ=1`, `g<2`: from zero, route alternates and state is `(1,1,0,0)` / `(0,0,1,1)` exactly; fixed point absent.
- **Fixed-point classification:** `diamond_gap3` (baseline A `2`, B `5`, `δ=1`) fixed point `a*=(1,1,0,0)` on `(0,1,3)`; direct step reproduces it. `diamond_symmetric`, `graded_plus_direct`, `c4_bidirected`: `0` fixed points.
- **Gradient class:** all `16` grid points have `c_a(A)=c_a(B)=2+a_1+a_2` and lex-first route A; closed-form trajectory exact through `t=7`.
- **Aggregate:** diamond graded identity exact for `δ∈{1,3/4,1/2}`, `a0∈{0,1/2,2}`; `δ=1` gives `A_t=2` for `t≥1`; non-graded totals `[0,1,2,1]`.
- **Availability:** `θ=5/2>cap=2`: trace `(3,3)→(5/2,5/2)→(9/4,9/4, disconnected)` then `(9/8,9/8),(9/16,9/16),...`; `θ=1`: `2+2^{-t}` for `t=0..11`, all routes present; zero state constant `(0,0)` with no route.
- **Observers:** demand witness `V_2(2,0)` identical in both worlds; `V_2(2,1)` differs; outside-cone witness `V_1(0,0)` identical (`ball [0,1,3]`, weights `(0→1)=1,(0→3)=1`), but `t=1` in-view activities differ.

**What the lab does not show.** No claim about infinite families, all graphs, continuous activity, asynchronous schedules, multi-demand flow-splitting, or physical geometry/curvature is inferred from these finite exact computations. The `36`-row scan is a bounded rational window; the `16`-point gradient grid is a sampled region, while the symbolic statement E3 is all-parameter within its hypotheses. The intermediate gap window, non-symmetric two-route transients, and general multi-route fixed-point counts beyond the enumerated carriers remain unclassified.

---

## 6. Unresolved items and redirection

- `[O]` **Intermediate two-route window** `2η/(2−δ)≤g<2η/δ` for `δ<1`: no fixed point, no exact 2-cycle (2.5); the piecewise-affine map on `d` is a contraction with threshold; classify its periodic/limit behaviour, rotation number, or prove existence of higher-period orbits. Bounded rational simulations are recorded but not extrapolated.
- `[O]` **General fixed-point existence/count** for arbitrary finite carriers, `(x,y)`, and `c0`: E2 reduces it to the combinatorial condition (2.3) over simple paths; characterizing when it holds (beyond the diamond dichotomy E2.1) is open.
- `[O]` **Multi-demand and flow splitting:** the law here routes one deterministic demand with unit usage. Multiple demands sharing links, fractional flow, and stochastic/asynchronous updates (including possibility of Lyapunov functions for potential-type congestion settings) are not analyzed; Rosenthal `[P]` potential methods may apply to some declared subclasses but are not transferred here.
- `[O]` **Signed/general profiles and coupling algebra:** E3 assumes gradients; E1–E2 assume nonnegative unit profiles. Whether endogenous use selects, preserves or destroys a common coupling algebra (W9-G A7a) is open; this lane declares the algebra rather than deriving it.
- `[O]` **Observer dynamics and learning:** E6 shows non-determination by a single radius-`R` view at `t=0`; it does not model repeated observation, inference updates, or whether an internal observer can learn demand/topology from a time series. Any optimality/uniqueness of `I` remains open.
- **Redirection:** the natural next step is not another finite fixed-point count but a classification of the feedback map (fixed/periodic/absorbing) across declared carrier classes and a precise statement of which global inputs (demand, outside topology) an internal observer must be given for prediction; any physical lift would require additional axioms far beyond this finite graph law (W8-J J6, W9-G §3).

---

## 7. Files, commands, validation

**Created (only these, Wave 10):**
- `notes/computation_as_spacetime/wave10/W10-G_endogenous_coupling.md` (this note)
- `experiments/computation_as_spacetime/wave10/W10_G_endogenous_coupling/w10g_lab.py`
- `experiments/computation_as_spacetime/wave10/W10_G_endogenous_coupling/results.json`
- `experiments/computation_as_spacetime/wave10/W10_G_endogenous_coupling/tests/test_w10g_lab.py`
- `experiments/computation_as_spacetime/wave10/W10_G_endogenous_coupling/README.md`

**Commands run (from this isolated worktree cwd):**
```bash
PYTHONDONTWRITEBYTECODE=1 python3 experiments/computation_as_spacetime/wave10/W10_G_endogenous_coupling/w10g_lab.py
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s experiments/computation_as_spacetime/wave10/W10_G_endogenous_coupling/tests -p 'test_*.py' -v
sha256sum experiments/computation_as_spacetime/wave10/W10_G_endogenous_coupling/results.json
```

**Recorded.** Producer `checks: 7/7`, `all_checks_pass=true`; `results.json` SHA-256 `5bf5b867548c2838ccaf32a3ab8d4b67584c67959cfc2173d1926b3de9a8bbc4`; independent suite `Ran 8 tests ... OK` (does not import producer; rebuilds carriers/paths/views/dynamics and includes `PYTHONHASHSEED=1,2` byte-identical rerun check); no prior file modified; no commit; no staged files.

**Scope statement.** Exact finite computations and symbolic proofs for the declared use–decay law only. No physical curvature, metric dimension, quantum-gravity, agency, evolutionary-selection or universal-response claim is made; no novelty is claimed over the cited congestion-game/adaptive-network prior art.
