# W9-G — Dynamical coupling: operational response functionals, conservation, and conditional universal-response theorems

**Program:** *Computation as Spacetime*, Wave 9, lane W9-G.
**Evidence labels:** `[P]` primary source read this pass (section/definition/theorem/equation stated); `[S]` secondary/reference record read this pass; `[R]` bibliographic record only; `[I]` inherited from a prior internal note read in full this pass (not re-fetched/re-proved here); `[H]` proved or exact derivation here; `[E]` exact finite computation in `experiments/computation_as_spacetime/wave9/W9_G_dynamical_coupling/` (`results.json`, independent `tests/`); `[B]` boundary/counterexample; `[D]` formulation/synthesis judgment; `[O]` unresolved.

**Audit-fix note.** This note was corrected in the Wave9 audit-fixes pass for adversarial finding E6: the bridge/cut corollary now applies only to reachable directed pairs whose paths cross the cut, unreachable pairs have `d_0^{use}=d_0^{avoid}=+∞` and undefined `Δ` (`∞−∞`), and the directed single-arc counterexample `u→v` is recorded. See `W9_AUDIT_FIXES.md`.

**Read this pass:** `DIRECTION.md`; `notes/computation_as_spacetime/wave9/WAVE9_BRIEF.md`; `notes/computation_as_spacetime/orientation.md`; Wave-8 `W8-J_dynamical_geometry.md`, `W8-C_task_language_geometry.md`, `SYNTHESIS_WAVE8.md` (§1.9 and open items), `W8-A_constructional_dependence.md` (orientation/scope only); Wave-6 `W6-C_uniform_geometry.md`; Wave-1 `D4-operational-metrics.md`. External primary sources read this pass are listed with exact locators in §7. Only this note and the new Wave-9 lab directory listed in §9 were created; no prior file was modified; no commit; no staged files.

---

## 0. Orientation record (per `AGENTS.md`, citing `DIRECTION.md`)

1. **Conceptual question from `DIRECTION.md`.** Cutting direction 4 asks how causal accessibility, communication cost, operational distance, and order/geometry respond to the addition, deletion, repair or activity change of persistent structures; how geometry measured by an external observer differs from geometry internal to the evolving organization; and whether repeated structure-to-carrier coupling yields common laws, invariants or conservation relations without installing a metric, clock or physical curvature. W8-J supplied exact finite **counterexamples** and an axiom ladder A1–A7 but no positive coupling theory. W9-G asks: what is the sharpest positive theory of structure-to-carrier response under named hypotheses, and what exact obstructions remain when each hypothesis is dropped?

2. **Alternative explanations and assumptions held open.** (i) A finite directed carrier `(X,L,c0)` with declared elementary links and positive costs (min-plus signalling cost, reachability, max-chain duration, poset invariants); (ii) an undirected weighted carrier with hop/ball views for internal observers; (iii) persistent structures as declared incidence/coupling profiles `κ_s:L→R` (metric coupling) or link supports `E_s` (availability coupling), with activity/status; (iv) geometry as a declared inference map `I(V_R(o))` from a rooted radius-`R` view, not an intrinsic possession; (v) fixed carrier, adapting carrier (topology changes), and inferred geometry kept as three separate model classes; (vi) dynamics (activity update law) kept strictly separate from one-step kinematic response; (vii) no primitive global clock, foliation, metric, dimension, lattice, topology, observer frame, physical substrate or quantum-gravity claim. Graph metrics, poset order and coupling profiles are supplied representations; `DIRECTION.md`'s separation of observable behaviour/interventions, causal realization, and geometric representation is kept throughout.

3. **What counts as conceptual advance, boundary result, or failure.** *Advance:* an explicit operational response calculus; exact positive universal-response/conservation theorems under named hypotheses, with matching counterexamples when hypotheses are dropped; a structural identity theorem for structure type vs coupling profile; an observer/horizon response theorem; exact finite corroboration. *Boundary:* exact no-go results: non-additivity/synergy, gradient-only conservation, non-monotone order dimension under relation addition, event-addition Lipschitz bound, matched-`(N,Δ)` opposite responses, outside-cone invisibility, and the axiom-dropping table. *Failure:* claiming a universal response or "common fabric" from coarse data `(N,Δ,D)`; treating a supplied coupling map, potential, unit or common κ-algebra as emergent; claiming connectivity change is physical curvature; counting checks/theorems as progress.

4. **Avoiding proxy progress.** The load-bearing content is (i) the operational definitions and response functionals; (ii) the positive theorem set G1–G6 under explicit A1–A7; (iii) the exact no-go/dropping witnesses G7; (iv) the explicit separation of dynamics, observer access and physical interpretation. The `7` check groups, `8` independent tests and finite tables are audit evidence only.

5. **Unresolved questions and redirection.** No physical curvature, metric signature, field equation, conservation law of physics, or quantum-gravity claim is derived; the "conservation" here is discrete graph cohomology of a declared additive link perturbation. No endogenous dynamics selects the coupling profiles; no learning/internal inference map is optimized; no assertion is made that real persistent structures (memory, repair modules) must couple additively or through one common κ-algebra. What remains open is the dynamical selection of coupling profiles, a state→history bridge with a local rule, and any regularity-class-independent response theory beyond the declared finite classes.

---

## 1. Model, response functionals and refined hypotheses

### 1.1 Finite coupled carriers

A **finite directed carrier** is `Γ=(X,L,c0)` with `X` finite and nonempty, `L⊆X×X` finite (no self-loops; both directions allowed), `c0:L→R_{>0}`. Define:

- **Causal accessibility** `\preceq_L := TC(L)` (reflexive-transitive closure); `\chi_L(x,y):=1[x\preceq_L y]`.
- **Minimum signalling cost**
  \[
  d_{c_a}(x,y):=\min_{P\in\Pi(x,y)}\sum_{e\in P}c_a(e),\qquad \infty\ \text{if }\Pi(x,y)=\varnothing,
  \]
  where `\Pi(x,y)` is the finite set of simple directed `x→y` paths. Since all admissible costs are positive, every cost-minimising directed walk contains a simple optimal subpath, so the simple-path minimum is exact.
- **Operational duration** `T_{\mathrm{op}}(x,y):=\max\{|P|:P\in\Pi(x,y)\}` (maximum number of elementary links in a simple directed path; for a DAG this is the chain-length analogue of D4 M2).
- **Order geometry:** if `L` is acyclic, `P_L=(X,<_{L})` with `x<_L y` iff `x\prec_L y`; write `h(P)` height, `w(P)` width, `\mathrm{comp}(P)` the comparability set, and `\dim_{OM}(P)` the Dushnik–Miller order dimension (least number of linear orders whose intersection is the partial order) `[P]` Trotter §5.1.1; `[S]` Encyclopedia of Mathematics.
- **Metric-doubling proxies:** for an undirected simple carrier `G=(V,E)` of max degree `\Delta`, the half-scale cover number is `\lambda_{1/2}(G):=\max_{v\in V}|B_1(v)|=\Delta+1` (the W8-J all-scales convention at `r=1/2`); the all-scales constant `\lambda(G)` is as in W8-J `[I]`. These are graph-metric quantities, **not spatial dimension**.

A **finite coupled carrier** adds a finite set `S` of persistent structures with declared support `\mathrm{supp}(s)⊆X` and a declared **coupling map** of one of two kinds (A2):

- **metric (additive) coupling:** a profile `\kappa_s:L→\mathbb R` per structure and activity vector `a∈A\subseteq\mathbb R^S` in the admissible convex domain `D:=\{a:c_a(e)>0\ \forall e\in L\}`, with
  \[
  c_a(e):=c_0(e)+\sum_{s\in S}a_s\,\kappa_s(e).
  \tag{1.1}
  \]
  Activity `a_s` may be positive, zero, signed (if still in `D`) or binary present/absent; a structure with a unit increment in activity is the elementary intervention.
- **availability coupling:** a declared link-support map `E_s⊆L` and an activity/status rule setting `L_a` to add, remove, or leave links in `E_s` (and possibly add new vertices/links in the adapting class). To keep the positive theorems clean, the fixed-carrier envelope theorem G1 is stated for (1.1) on fixed `(X,L)`; availability/adapting interventions are handled by the sign calculus G6 and observer theorem G5.

For an intervention `τ` taking `(L,c,a)→(L',c',a')`, and any declared functional `Q`, the **response** is `\Delta_Q^τ:=Q(\text{after})-Q(\text{before})` when ordered, or the symmetric difference/inclusion for set-valued `Q`. Explicit operational response functionals used in this lane:

| Symbol | Definition | Type |
|---|---|---|
| `R^{\mathrm{acc}}_\tau(x,y)` | `\chi_{L'}(x,y)-\chi_L(x,y)` | `{-1,0,1}` accessibility change |
| `R^{\mathrm{cost}}_\tau(x,y)` | `d_{c'}(x,y)-d_c(x,y)` | `\mathbb R\cup\{\pm\infty\}` |
| `R^{\mathrm{dur}}_\tau(x,y)` | `T_{L'}(x,y)-T_L(x,y)` | `\mathbb Z\cup\{\pm\infty\}` |
| `R^{\mathrm{route}}_\tau(x,y)` | symmetric difference of `\operatorname{Opt}_c(x,y)` and `\operatorname{Opt}_{c'}(x,y)` | optimal-route change |
| `R^{\mathrm{ord}}_\tau` | changes in `\mathrm{comp}(P_L)`, `h`, `w`, `\dim_{OM}` | order-geometry response |
| `R^{\lambda}_\tau` | change in `\lambda_{1/2}` (or all-scales `\lambda`) | graph-metric doubling response |
| `R^{\mathrm{ext}}`, `R^{\mathrm{int}}`, `R^{\mathrm{inf}}` | relative to full carrier, rooted view `V_R(o)`, or `I(V_R(o))` | observer-indexed response |

A **structure response profile at base state** is the vector of these functionals for the elementary intervention activating `s`.

### 1.2 External, internal and inferred observers

- **External observer** `\mathcal O_{\mathrm{ext}}` sees the complete carrier `(X,L,c_0,a)`, the structure decomposition, and the full intervention history (keeping historical events as in W8-J §1.1).
- **Internal observer** `\mathcal O_{\mathrm{int}}(o,R)` observes the **rooted radius-`R` induced view** `V_R(o)`:
  \[
  V_R(o):=\Big(B_R(o),\ d_{\mathrm{hop}}(o,\cdot)|_{B_R(o)},\ \ell,\ w|_{E[B_R(o)]}\Big),
  \]
  where `B_R(o)` is the unweighted hop ball `{v:d_{\mathrm{hop}}(o,v)≤R}`, `\ell` records vertex labels/activities, and `w` records induced link weights/activities. (For directed causal carriers, replace the hop ball by the directed causal cone of depth `R` and induced order; all positive observer statements below are stated in the declared undirected view class, with the directed order witness in G5(iv).)
- **Inferred geometry** is `I(V_R(o))` for any declared inference map `I` from views to whatever geometric descriptor is claimed. No optimality, learning or intrinsicness of `I` is asserted.

### 1.3 Refined A1–A7 hypotheses

W8-J listed A1–A7 informally. W9-G refines them into the hypotheses actually used by the positive theorems; none is asserted to be a physical law or a consequence of the others.

- **A1 (link/cost/functional semantics).** Declare the elementary link relation `L`, its direction, positive baseline costs `c0`, and which response functional is under discussion among reachability `\chi_L`, min-plus cost `d_c`, max-chain duration `T_{\mathrm{op}}`, order invariants, or graph-metric doubling. Min and max are not interchanged, and a relation change is evaluated on the declared active-carrier convention.
- **A2 (structure-to-carrier coupling map).** Declare each structure's coupling profile `\kappa_s` (metric channel) or support `E_s` (availability channel), the activity domain `D`, and units/coupling strength. The map `s\mapsto\kappa_s` is the formal stand-in for a source/field coupling; it is supplied structure, not derived from the structure's name or persistence.
- **A3 (scale/refinement and gauge calibration).** Declare the refinement class (e.g., elementary link = unit, fixed subdivision gauge), a length/cost standard, and the gauge convention for potentials. Without it, subdivision multiplies distances/responses (`P6` distances `5,10,15` for `k=1,2,3`), and an absolute potential has no operational meaning; only potential differences `\phi(y)-\phi(x)` are gauge-invariant under `\phi\mapsto\phi+\mathrm{const}`.
- **A4 (representation and coarse-graining).** Declare whether geometry is a functional of the current-state quotient (active links and present structures) or of the full event history (including damage/repair events), and whether subdivision/refinement counts as the same presentation. Repair restores state but adds events to history.
- **A5 (carrier regularity class).** Declare the class on which a universal response is claimed (e.g., connected undirected graph, bounded-degree/bounded-doubling family, acyclic finite poset, strongly connected directed carrier). Coarse parameters `(N,\Delta,D)` alone are not a regularity class.
- **A6 (activity dynamics / transition law).** Declare the update law `a_t\mapsto a_{t+1}` (and any conservation/field equation) together with initial/boundary data. The response theorems G1–G5 are one-step kinematics; they do not determine a history.
- **A7 (universality across structure types and observers).** Two clauses: **(A7a)** all structures of interest couple through the same declared `\kappa`-algebra and units (so no structure-type-specific coupling channel exists); **(A7b)** a declared observer access map (external full carrier, or internal `V_R(o)`, plus inference `I`). Without A7a different types may couple arbitrarily; without A7b internal and external responses are different functionals.

**Conditional-universality convention.** A theorem below names exactly the hypotheses it uses. "Universal response" means universal *within the declared class*; no unqualified claim across all carriers or all structure types is made.

---

## 2. Positive structure-to-carrier theory

### Theorem G1 (Envelope, concavity, monotonicity, derivative and detour-clamp)

**Hypotheses:** A1 (min-plus cost over fixed finite directed `(X,L)` with positive costs) and A2 (additive profile (1.1), `a∈D` convex open). Let `x≠y` with `\Pi(x,y)≠∅`, and for a path `P` put `c_0(P):=\sum_{e∈P}c_0(e)` and `\kappa_s(P):=\sum_{e∈P}\kappa_s(e)`.

**(i) Envelope representation.** For every `a∈D`,
\[
d_{c_a}(x,y)=\min_{P\in\Pi(x,y)}\Big(c_0(P)+\sum_{s\in S}a_s\,\kappa_s(P)\Big).
\tag{2.1}
\]
Hence `a\mapsto d_{c_a}(x,y)` is the pointwise minimum of finitely many affine functions on `D`: it is **concave**, continuous, and piecewise-linear (at most `|\Pi(x,y)|` affine pieces). If `\kappa_s(e)≥0` for all `e,s`, then `d_{c_a}(x,y)` is componentwise nondecreasing in `a`; if `a≥a'` componentwise in `D`, then `d_{c_a}(x,y)≥d_{c_{a'}}(x,y)`.

**(ii) Directional derivatives.** For `h∈\mathbb R^S` and small `\varepsilon>0` with `a+\varepsilon h∈D`,
\[
D^+d_{c_a}(x,y)[h]=\min_{P\in\operatorname{Opt}_{c_a}(x,y)}\sum_{s}h_s\kappa_s(P),
\qquad
D^-d_{c_a}(x,y)[h]=\max_{P\in\operatorname{Opt}_{c_a}(x,y)}\sum_{s}h_s\kappa_s(P).
\tag{2.2}
\]
Consequently, for a single direction `h=e_s` and any finite step `t>0` with `a+te_s∈D`, if `\kappa_s(P)\in[m_s,M_s]` for every `P∈\Pi(x,y)`, then
\[
t\,m_s\ \le\ d_{c_{a+te_s}}(x,y)-d_{c_a}(x,y)\ \le\ t\,M_s.
\tag{2.3}
\]
In particular, if `\kappa_s(e)=1` on a support `E_s` and every simple `x-y` path meets `E_s` at most once (`\kappa_s(P)\in\{0,1\}`), the finite-step response is in `[0,t]`, with `0` iff a baseline optimal path avoids `E_s`, and `t` if every path meets `E_s` (it can also equal `t` when an avoiding path exists but its detour gap is `≥t`).

**(iii) Detour-clamp lemma.** Suppose, in the setting of (ii), `\kappa_s(e)=1_{e∈E_s}` for a support `E_s` such that every simple `x-y` path meets `E_s` at most once, and activate `s` by `t≥0` from activity zero (all other activities fixed at their baseline). Let
\[
d_0^{\mathrm{use}}:=\min_{\substack{P\in\Pi(x,y)\\P\cap E_s\ne\varnothing}}c_0(P),\qquad
d_0^{\mathrm{avoid}}:=\min_{\substack{P\in\Pi(x,y)\\P\cap E_s=\varnothing}}c_0(P),
\]
with `\min\varnothing=+\infty`. Then
\[
d_{c_t}(x,y)=\min\{d_0^{\mathrm{avoid}},\ d_0^{\mathrm{use}}+t\},
\tag{2.4}
\]
and the exact response, for pairs with at least one directed `x-y` path, is
\[
\Delta_s^t d(x,y)=
\begin{cases}
0, & d_0^{\mathrm{use}}=+\infty\ \text{and }d_0^{\mathrm{avoid}}<+\infty,\\
t, & d_0^{\mathrm{avoid}}=+\infty\ \text{and }d_0^{\mathrm{use}}<+\infty,\\
\max\{0,\min\{t,\ d_0^{\mathrm{avoid}}-d_0^{\mathrm{use}}\}\}, & \text{both finite}.
\end{cases}
\tag{2.5}
\]
For pairs with no directed `x-y` path, `d_0^{\mathrm{use}}=d_0^{\mathrm{avoid}}=+\infty`; the expression `\infty-\infty` is undefined, so `\Delta_s^t d(x,y)` is left undefined and (2.5) is asserted only when at least one directed `x-y` path exists.

**Corollary G1.1 (universal bridge/cut response for reachable crossing pairs).** If `E_s` is a single link that is a bridge of the underlying undirected carrier (or a directed cut crossed at most once by any simple path), then for every **reachable** ordered pair `(x,y)` (`\Pi(x,y)\ne\varnothing`) whose directed `x→y` paths cross the cut, `d_0^{\mathrm{avoid}}=+\infty`, `d_0^{\mathrm{use}}<+\infty`, and `\Delta_s^t d(x,y)=t`, independent of the rest of the carrier. For a bridge, reachable pairs on the same side have no simple path meeting `E_s`, so `d_0^{\mathrm{use}}=+\infty`, `d_0^{\mathrm{avoid}}<+\infty` and `\Delta_s^t d(x,y)=0`. If `(x,y)` is not reachable (`\Pi(x,y)=\varnothing`, equivalently `d_0^{\mathrm{use}}=d_0^{\mathrm{avoid}}=+\infty`), the corollary does not apply and `\Delta_s^t d(x,y)` is undefined (`\infty-\infty`). Counterexample: on the directed carrier with the single arc `u→v`, the pair `(v,u)` is separated by the underlying undirected bridge cut but has no directed `v→u` path, so both one-sided minima are `+\infty` and the response is not `t`; similarly any directed pair across the cut oriented against the arc has no directed path. For a general support with both using and avoiding simple paths, the clamp formula (2.5) applies and the response need not be `0` or `t`.

**Proof.**
(i) Positive costs imply every optimal walk is simple, hence (2.1). For concavity, for every `P`, `a\mapsto c_0(P)+\sum_s a_s\kappa_s(P)` is affine; the pointwise minimum of affine functions satisfies `f(\theta a+(1-\theta)b)=\min_P[\theta L_P(a)+(1-\theta)L_P(b)]≥\theta\min_P L_P(a)+(1-\theta)\min_P L_P(b)=\theta f(a)+(1-\theta)f(b)`. Finite minimum implies continuity and piecewise-linearity. Monotonicity follows termwise from `\kappa_s≥0`.
(ii) Put `L_P(a)=c_0(P)+\sum_s a_s\kappa_s(P)`. For `P∈\operatorname{Opt}_{c_a}`, `L_P(a)=d_{c_a}`; for `P∉\operatorname{Opt}`, `L_P(a)>d_{c_a}`. Thus for sufficiently small `\varepsilon>0`, only active optimal paths can attain the minimum of `L_P(a)+\varepsilon\sum_s h_s\kappa_s(P)`, giving the right derivative; for `\varepsilon<0`, a path with maximal `\sum_s h_s\kappa_s(P)` among active optima minimises, giving the left derivative. (The finite path set ensures a uniform positive gap to inactive paths for small `\varepsilon`.) The step bounds (2.3) follow by integrating the monotone derivative `D^+d` (or concavity) over `[0,t]`; the `0/1` specialisation is immediate.
(iii) Since `\kappa_s(P)=0` for avoiding paths and `=1` for using paths, (2.1) gives `\min(d_0^{\mathrm{avoid}},d_0^{\mathrm{use}}+t)=d_t`. At `t=0`, `d_0=\min(d_0^{\mathrm{use}},d_0^{\mathrm{avoid}})`. Evaluate the three cases: no using path gives `d_t=d_0=d_0^{\mathrm{avoid}}`; no avoiding path gives `d_t-d_0=t`; when both finite, `d_t-d_0=\min(d_0^{\mathrm{avoid}},d_0^{\mathrm{use}}+t)-d_0`, which equals `\min(t,\mathrm{gap})` if `d_0^{\mathrm{use}}<d_0^{\mathrm{avoid}}` and `0` otherwise (including the tie), i.e. `\max(0,\min(t,\mathrm{gap}))`. For a bridge support, reachable separated pairs have `d_0^{\mathrm{avoid}}=∞` and `d_0^{\mathrm{use}}<∞`, giving `t`; reachable same-side pairs have `d_0^{\mathrm{use}}=∞` and `d_0^{\mathrm{avoid}}<∞`, giving `0`; unreachable pairs have `d_0^{\mathrm{use}}=d_0^{\mathrm{avoid}}=∞` and `Δ` is undefined (`∞−∞`). A general support with both using and avoiding simple paths is governed by the clamp formula. ∎

**What this is and is not.** Concavity/piecewise-linearity of shortest-path costs as a pointwise minimum of affine path costs is standard parametric-shortest-path prior art (`[P]` Gajjar–Radhakrishnan §1, equation `C(λ)=\min_P C(P)(λ)` and Fig. 1 lower envelope); the exact multi-activity envelope, derivative identity (2.2), and detour-clamp formula (2.5) with its bridge/cut corollary are the operational response content supplied here. It is a declared coupling calculus, not a physical field law.

**Finite corroboration `[E]`.** `parallel2`: baseline `d(0,3)=2`; unit activation of `s` on `0→1` or `t` on `0→2` gives `2` individually (`\mathrm{gap}=0`, clamp `0`) and `3` jointly; both single-structure clamp checks hold. Rational triangle `(0,1)=(1,2)=1`, direct `(0,2)=3/2`: `d(0,2)(a)=\min(3/2+a,2)`, breakpoint `a=1/2`, concave on the sampled grid, right derivative at `0` equals `1` and left derivative at `1` equals `0`; for `t=3/2`, `\mathrm{gap}=1/2` and direct response `1/2` equals (2.5). `P5` middle-edge bridge: all `12` cross ordered pairs respond `1`, all `8` same-side ordered pairs respond `0`.

---

### Theorem G2 (Conservation iff gradient; finite Helmholtz/cycle decomposition)

**Hypotheses:** A1 + A2 on a finite directed carrier `(X,L,c_0)`; a perturbation profile `w:L→\mathbb R` (one structure of unit activity, or a direction in profile space).

**(i) Gradient characterisation.** Consider the perturbation sum `\Delta_w(P):=\sum_{e∈P}w(e)` along directed walks (finite link sequences). The following are equivalent when `L` is strongly connected (every ordered pair has a directed path); without strong connectivity, (b)⇔(c) and (b)⇒(a) still hold, while (a)⇒(b) needs directed path comparisons (scope note below):

- **(a) Path independence:** for every `x,y` and every two directed walks `P,Q` from `x` to `y`, `\Delta_w(P)=\Delta_w(Q)`. Equivalently, for every directed closed walk, `\Delta_w=0`.
- **(b) Gradient:** there exists a potential `\phi:X→\mathbb R` (unique up to an additive constant on each weak component) such that
  \[
  w(u\to v)=\phi(v)-\phi(u)\qquad\text{for every }(u,v)\in L.
  \tag{2.6}
  \]
- **(c) Zero oriented cycle circulation:** treating the directed links as an oriented multigraph (so antiparallel links `u→v` and `v→u` form a 2-cycle), for every simple cycle `C` of the underlying multigraph, traversed in an arbitrary orientation with sign `+1` when a link is traversed along its direction and `-1` against it, `\sum_{e∈C}\pm w(e)=0`.

**(ii) Response of a gradient coupling.** If `w` is a gradient `w=d\phi`, then for every baseline `c_0` and every `t` with `c_0+t w>0` on `L`,
\[
d_{c_0+tw}(x,y)=d_{c_0}(x,y)+t\big(\phi(y)-\phi(x)\big)
\qquad\text{for all reachable }x,y,
\tag{2.7}
\]
the set of optimal paths `\operatorname{Opt}_{c_0+tw}(x,y)=\operatorname{Opt}_{c_0}(x,y)` is unchanged (every path shifts by the same endpoint constant), accessibility and `T_{\mathrm{op}}` are unchanged (`L` fixed), and the response is independent of the chosen route and of the baseline costs (the endpoint potential itself depends on the declared carrier and gauge). It is additive over structures (`\phi` sums) and gauge-invariant under `\phi\mapsto\phi+\mathrm{const}`. In the other direction, if the perturbation sums `\Delta_w(P)` are path-independent on a strongly connected carrier, then `w` is a gradient and (2.7) holds.

**(iii) Cycle-space dimensions and Helmholtz decomposition.** Let `G` be a connected undirected carrier with `n` vertices, `m` edges, oriented once, and let `B∈\mathbb R^{n×m}` be its vertex-edge incidence matrix (`-1` at the tail, `+1` at the head). Then
\[
\mathbb R^E=\operatorname{im}(B^{\top})\oplus\ker(B),\qquad
\dim\operatorname{im}(B^{\top})=n-1,\qquad
\dim\ker(B)=m-n+1=\beta_1(G),
\tag{2.8}
\]
the orthogonal Helmholtz decomposition into gradients and divergence-free circulations (standard linear algebra; the graph Hodge/Helmholtz decomposition is `[P]` Lim §2.3 Theorem 5.2, §3.3–3.4 eqs. (3.2), (3.5)–(3.6), Table 2 "conservative = im(grad)"; `grad` is `B^{\top}` in our sign convention). A profile is a gradient iff it lies in `\operatorname{im}(B^\top)`, equivalently every oriented cycle circulation vanishes. On a tree (`\beta_1=0`), every oriented 1-cochain is a gradient. On a carrier with `\beta_1>0`, non-gradient (circulation) profiles exist and the gradient projection is the unique conservative component; the residual affects route selection and cannot be absorbed into an endpoint potential.

**(iv) Undirected symmetric consequence.** On a bidirected carrier with **symmetric** cost coupling `w(u,v)=w(v,u)`, every directed 2-cycle `u\to v\to u` has `\Delta_w=2w(u,v)`, so a nonzero symmetric profile is never a gradient; gradient coupling requires antisymmetric directed link-cost changes. With the standard inner product on directed arcs, symmetric profiles are orthogonal to every gradient `d\phi` (since `d\phi` is antisymmetric), so their gradient component is zero; the fixed-carrier response to a symmetric coupling is generically route/circulation-mediated rather than an endpoint potential difference.

**Proof.**
(b)⇒(a): telescoping along any directed walk. (a)⇒(b) on a strongly connected `L`: fix `x_0`, define `\phi(x):=\Delta_w(P_x)` for any directed walk `x_0→x` (well-defined by (a)); for an edge `x→y`, the walk `P_x` followed by `x→y` gives `\phi(y)=\phi(x)+w(x→y)`. (b)⇒(c): a cycle telescopes. (c)⇒(b): standard graph cohomology on the oriented multigraph: if every simple cycle circulation vanishes, pick a spanning forest, define `\phi` by tree-path sums from a root; the circulation condition on each fundamental cycle (including antiparallel 2-cycles) shows `w(e)=\phi(v)-\phi(u)` on every non-tree link as well. (In the undirected oriented 1-cochain convention, `\operatorname{im}(B^\top)` is exactly the zero-circulation space; Lim §3.3–3.4 and Example 3.2 state the same `grad`/`curl`/harmonic distinction. Note Lim's `curl` sees only clique triangles; on `C_4` all edge flows are `curl`-free while the constant flow is harmonic and not a gradient, so zero **all-cycle** circulation, not merely zero triangle curl, is the gradient criterion.)
(ii) Every path `P` from `x` to `y` has `(c_0+tw)(P)=c_0(P)+t(\phi(y)-\phi(x))`. Taking minima gives (2.7); the additive shift is the same for every path, so the `argmin` set is unchanged. Conversely, path independence gives a `\phi` by (i).
(iii) Standard rank-nullity for the incidence matrix of a connected graph (`\operatorname{rank}B=n-1`, `\dim\ker B=m-n+1`) and orthogonality `\operatorname{im}(B^\top)\perp\ker(B)` via `\langle B^\top\phi,x\rangle=\langle\phi,Bx\rangle`.
(iv) Sum `w(u,v)+w(v,u)=2w(u,v)` around a 2-cycle; zero requires `w(u,v)=0`. ∎

**Scope of (i).** For non-strongly-connected carriers, (b)⇔(c) remains exact (gradient iff zero oriented cycle circulation), and (b)⇒(a) remains exact; (a)⇒(b) requires enough directed path comparisons to detect every oriented cycle. The DAG diamond `0→1→3`, `0→2→3` is such a case: the two directed `0→3` paths differ by exactly the underlying 4-cycle circulation `w(0,1)+w(1,3)-w(0,2)-w(2,3)`, so path independence ⇔ that circulation zero ⇔ gradient. The finite exhaustive check is on strongly connected carriers; the general structural statement is labelled with its strong-connectivity/comparison hypothesis.

**Finite corroboration `[E]`.** Exhaustive over all `18` strongly connected directed graphs on `3` vertices and all `2970` profiles `w∈\{-1,0,1\}^{|L|}`: gradient exists iff all simple directed cycle sums vanish in every one of the `2970` cases (`2838` non-gradient profiles); every gradient satisfies `\Delta_w(P)=\phi(y)-\phi(x)` on all simple paths. `C_3` directed cycle with baseline `10` and `\phi=(0,1,2)`: all `6` ordered pairs satisfy (2.7) at `a=0,1`. Bidirected square with nonuniform positive baseline: for `a=0,1/2,1`, (2.7) holds and the optimal path sets are identical before/after. Incidence ranks: `P5` `(n,m)=(5,4)`, gradient `4`, circulation `0`; `C4` `3/1`; `K4` `3/3`; `K3,3` `5/4`; all equal `n-1` and `m-n+1`. Symmetric `+1` on a bidirected edge gives 2-cycle sum `2` (not gradient). DAG diamond path sums: gradient `[3]`, non-gradient `[3,4]`, underlying circulations `0` and `-1`.

---

### Theorem G3 (Coupling-profile identity and context dependence)

**Hypotheses:** A1 + A2 on the fixed-carrier additive class (1.1); no observer restriction.

**(i) Profile identity.** If two persistent structures `s,t` have `\kappa_s(e)=\kappa_t(e)` for every `e∈L`, then for every baseline `c_0`, every admissible activity vector `a`, every pair `(x,y)` and every `t` with `a+te_s,a+te_t∈D`,
\[
\Delta_s^t d(x,y)=\Delta_t^t d(x,y),
\]
and all route/order/duration responses coincide (they depend only on the active weight vector `c_a`, which is identical for the two structures). More generally, in the additive class the entire response profile is a functional of the incidence vector `(\kappa_s(e))_{e∈L}` and the carrier context, not of structure name, kind or internal makeup.

**(ii) Separation of distinct profiles.** If `\kappa_s(e)\ne\kappa_t(e)` for some link `e=(u,v)`, then on the two-vertex one-link carrier `X=\{u,v\}`, `L=\{e\}`, `c_0(e)=1`, for sufficiently small admissible `t>0` single-structure activation from zero gives `\Delta_s^t d(u,v)=t\kappa_s(e)` and `\Delta_t^t d(u,v)=t\kappa_t(e)`, which differ. Hence distinct profiles are operationally distinguishable in the declared class; the equivalence classes of structures under response are exactly the equality classes of their declared coupling profiles.

**(iii) Context dependence despite identical profile shape.** Equal profile **shape** on different carriers or placements need not give equal response magnitude. A single-link unit support on a bridge gives response `t` for separated pairs (G1 corollary), whereas the same single-link support on the direct edge `(0,2)` of a triangle with alternate route cost `3/2` and direct baseline cost `1` gives only `\min(1,1/2)=1/2`; placed on the off-shortest edge `(0,1)` for pair `(0,2)` it gives `0`. Thus response is relational: `(\kappa_s, c_0, \text{carrier context})`, not `\kappa_s` alone.

**Proof.** (i) Immediate from (1.1) and definition of `d_a=\min_P(c_a(P))`; if `c_a` is identical, every response functional of the active carrier is identical. (ii) On the one-link carrier, `d_a(u,v)=c_0(e)+a_s\kappa_s(e)+a_t\kappa_t(e)`. (iii) Direct evaluation of (2.5) on the three declared cases. ∎

**Consequence for "common fabrication".** Under A1+A2, a common response law across different kinds of persistent structures (memory blocks, repair modules, relays, clocks) is equivalent to declaring **A7a**: that all types map into the same `\kappa`-algebra with common units and evaluation functional. A7a is an axiom of the model, not derived from the structure's persistence or role. Once A7a is declared, G3(i) makes the coupling universal within the class (`s,t` with equal `\kappa` are indistinguishable; all respond via G1); absent A7a, different types can have different profiles and there is no common coupling.

**Finite corroboration `[E]`.** Single-edge carrier: `\kappa=0,1,2` gives `d(u,v)` at activities `0,1,2`: `(1,1,1)`, `(1,2,3)`, `(1,3,5)` respectively; responses separate profiles. Same `\kappa` under names `s,t` gives identical weight vectors for `a∈\{0,1/2,1\}`. Context responses: bridge `1`, triangle on shortest edge `1/2`, triangle off shortest `0`.

---

### Theorem G4 (Non-additivity: synergy and saturation; no linear conservation over structures)

**Hypotheses:** A1 + A2 nonnegative additive coupling (1.1) on a fixed finite carrier.

**(i) Synergy (superadditivity).** On the directed `4`-vertex carrier with two edge-disjoint `0→3` routes `0→1→3` and `0→2→3`, all baseline link costs `1`, with structure `s` on `0→1` and `t` on `0→2` (unit profiles, unit activation). Then `d_0(0,3)=2`, `\Delta_s d=0`, `\Delta_t d=0`, but `\Delta_{s,t}d=3-2=1>0+\Delta_s+\Delta_t`. Zero individual response does not imply joint irrelevance: route switch to the common alternative masks each single activation, while joint activation removes both alternatives.

**(ii) Saturation (subadditivity).** On the same topology, let route `0→1→3` have baseline cost `1` (`0.5+0.5`) and route `0→2→3` have baseline cost `3` (`1.5+1.5`); place `s` on `0→1` and `t` on `1→3`, each with unit profile and activity `2`. Then `d_0=1`, `\Delta_s d=\Delta_t d=2`, but `\Delta_{s,t}d=2<2+2`: both lifts are capped by the fixed avoiding route cost `3`.

**(iii) Gradient exception.** If the two profiles are gradients (`\kappa_s=d\phi_s`, `\kappa_t=d\phi_t`), then by G2(ii) `d_{t_s+t_t}-d_0 = \Delta_s+\Delta_t` exactly for every pair and every admissible activity; the endpoint potential telescopes. Thus additive conservation across structures is not a general consequence of A1+A2; it holds exactly in the conservative/gradient subclass (and can hold accidentally on carriers/pairs with a single optimal route throughout).

**Proof.** Direct evaluation of (2.1) on the two declared carriers; the gradient case is (2.7). ∎

**Consequence.** There is no linear "response = sum of structure contributions" law in the general additive class; any claim of a conserved total structure-to-carrier response must supply both the coupling form (gradient/conservative) and the carrier class (cycle rank zero or restricted routes). The exact witnesses are finite and rational; they are not asymptotic.

**Finite corroboration `[E]`.** `parallel2` table `d(0,3)`: `(0,0)=2,(1,0)=2,(0,1)=2,(1,1)=3`; `saturation` table `d(0,3)`: `(0,0)=1,(2,0)=3,(0,2)=3,(2,2)=3`; gradient two-structure additivity on directed `C_3` checked for `9` activity pairs.

---

### Theorem G5 (Observer response: visibility, horizon, radius, inference factorization and internal order)

**Declared undirected view class.** `G=(X,E,w)` finite connected undirected carrier with vertex labels `\ell` and positive weights; `B_R(o)` is the unweighted hop ball; `V_R(o)` is the rooted radius-`R` induced labelled weighted view of §1.2.

**(i) Exact fixed-topology visibility criterion.** Suppose an intervention changes only vertex labels on a set `S_X⊆X` and edge weights on a set `S_E⊆E`, leaving `X,E` and the hop ball fixed. Then
\[
V_R(o)\text{ changes}\quad\Longleftrightarrow\quad
\Big(S_X\cap B_R(o)\ne\varnothing\Big)\ \text{or}\ \Big(\exists\,e=\{u,v\}\in S_E:\ \{u,v\}\subseteq B_R(o)\Big).
\tag{2.9}
\]
*Proof.* With fixed hop ball, `V_R(o)` is exactly the depths `d_{\mathrm{hop}}(o,\cdot)` on `B_R(o)`, the vertex labels on `B_R(o)`, and the weights of edges with both endpoints in `B_R(o)`. A label change outside `B_R(o)` is not recorded; an edge-weight change with an endpoint outside is not an edge of the induced subgraph on `B_R(o)`; conversely any change inside the recorded data changes the tuple. ∎

**(ii) Outside-cone invisibility and inferred-geometry factorization.** In the fixed-topology class, if `S_X∩B_R(o)=∅` and every changed edge has at least one endpoint outside `B_R(o)`, then `V_R(o)` is unchanged, hence **every** internal functional `f(V_R(o))` — including any inferred geometry `I(V_R(o))` for any inference map `I` — has zero response, while external response functionals may change arbitrarily. For adapting topology, the exact general statement is `V_R(o)_{\rm before}=V_R(o)_{\rm after}` iff the rooted depth-labelled induced weighted views on the respective hop balls coincide; a sufficient outside-cone condition is that all changed/added links have both endpoints outside `B_R^{\rm before}(o)` and the hop ball itself is unchanged. No inference map `I` can make an internal observer distinguish two external worlds with the same `V_R(o)`; an inferred response is a function of the observation, not of the external realization. (This is the response-functional restatement of W8-J Proposition J3.1–J3.2 `[I]`, now indexed to the explicit view tuple and all functionals.)

**(iii) Exact radius lemma (unweighted carrier).** In a finite connected unweighted carrier, for `x,y∈X` and integer `R`, if
\[
R\ \ge\ d_{\mathrm{hop}}(o,x)+d_{\mathrm{hop}}(x,y),
\tag{2.10}
\]
then every geodesic from `x` to `y` lies in `B_R(o)`, so the internal induced view determines `d(x,y)` exactly. If the inequality holds for both the baseline and post-intervention carriers, it determines the exact cost response `\Delta d(x,y)` as well. The hypothesis is sufficient, not necessary: a pair can lie in `B_R(o)` while all geodesics leave the ball.

*Proof.* For `z` on a geodesic `x→y`, `d_{\mathrm{hop}}(o,z)≤d_{\mathrm{hop}}(o,x)+d_{\mathrm{hop}}(x,z)≤d_{\mathrm{hop}}(o,x)+d_{\mathrm{hop}}(x,y)≤R`. Hence the geodesic is included in the induced ball and its length is visible. ∎

**(iv) Internal order/dimension non-determination.** For a finite poset carrier and a rooted directed causal view `V_R(o)` that records only the induced order on events within causal radius `R`, the internal view does not determine the global order dimension. Exact witness: `P` = `3`-event chain `0<1<2` has `\dim_{OM}=1`; `P'` = the same chain plus a disjoint event `3` has `\dim_{OM}=2` (by the disconnected-poset formula `\dim(P)=\max\{2,\max\dim Q_i\}`, `[P]` Trotter p.74, or directly: the two extensions `3,0,1,2` and `0,1,2,3` intersect to `P'`, and one extension cannot realize an incomparable pair). With root `0` and causal radius `1`, both views are the same `{0,1}` with `0<1`, while external order dimension responds `1→2`.

**Proof.** (i)–(iii) as above; (iv) direct enumeration and explicit realizer. ∎

**Finite corroboration `[E]`.** Fixed-topology visibility: `P6`, root `0`, `R=2`, `B_2(0)=\{0,1,2\}`; exhaustive over all `6` vertex-label toggles and all `5` edge-weight changes, `V_R` changes exactly when (2.9) predicts (all `11` cases match). `P8` far chord `(4,7)`: `V_2(0)` unchanged, external `d(0,7):7→5`, diameter `7→6`; in-cone chord `(0,2)` changes `V_2(0)` and `d(0,2):2→1`. Radius lemma: implication verified exhaustively on `P6` (all `R=0..5`, all ordered pairs); strict witness on `C6` root `0`, `R=2`, pair `(2,4)`: both in `B_2(0)`, full distance `2`, induced ball distance `4` (all geodesics go through vertex `3` at hop distance `3`). Internal order witness: chain3 has `1` linear extension and dimension `1`; chain3+isolated has `4` extensions, dimension `2`, explicit `2`-realizer verified, internal radius-`1` view equal.

---

### Theorem G6 (Order/dimension response: Lipschitz bounds, non-monotonicity, metric reversal, sign calculus)

**Hypotheses:** declared carrier/semantics A1; finite classes only.

**(i) Relation addition on fixed `X` (monotone invariants, non-monotone order dimension).** If `L⊆L'` on the same finite `X`, with added links given positive costs and `c'|_L=c`, then:
- `\chi_L(x,y)≤\chi_{L'}(x,y)` for all `(x,y)` (accessibility inclusion);
- `d_{c'}(x,y)≤d_c(x,y)` for all reachable pairs (min-cost nonincreasing; `\infty` handled);
- `T_{\mathrm{op}}'(x,y)≥T_{\mathrm{op}}(x,y)` for all pairs with paths (max duration nondecreasing);
- for acyclic carriers, `\mathrm{comp}(P_L)⊆\mathrm{comp}(P_{L'})`, `h(P_{L'})≥h(P_L)`, `w(P_{L'})≤w(P_L)`;
- **order dimension has no fixed sign.** Exact `6`-element sequence `A_6⊂S_3⊂C_3`: `\dim_{OM}=2→3→2` while height `1→2→2`, width `6→3→3`, comparability `0→6→9` of `15`. (`S_3` has `48` linear extensions and no `2`-extension realizer; an explicit `3`-realizer works; `C_3` has `36` extensions and an explicit `2`-realizer; `A_6` has the two reverse orders.) Proof of `S_3` lower bound: if `b_i<a_i` in an extension and `b_j<a_j` in the same extension for `i≠j`, the required `a_i<b_j`, `a_j<b_i` give a cycle in a total order; hence at least `3` extensions; explicit `L_i=(a_j:j\ne i),b_i,a_i,(b_j:j\ne i)` realizes `S_3`. `C_3` two-order realizer as in W8-C `[I]`.

**(ii) Single-event addition/removal Lipschitz bound.** Let `P` be a finite poset on at least two points and `x∈P`. Then
\[
\dim_{OM}(P-\{x\})\ \le\ \dim_{OM}(P)\ \le\ 1+\dim_{OM}(P-\{x\}),
\tag{2.11}
\]
so adding one event increases order dimension by `0` or `1` and removal decreases it by `0` or `1`; in one-sided form `0≤\dim(P+x)-\dim(P)≤1` for any one-element extension. The lower inequality is induced-subposet monotonicity. For the upper inequality (Hiraguchi; `[P]` Barrera-Cruz–Prag–Smith–Taylor–Trotter Theorem 3.1, with proof read on p.249), let `Q=P-\{x\}` have a `d`-extension realizer `L_1,\dots,L_d`. For `i<d`, let `M_i` be any linear extension of `P` restricting to `L_i` on `Q`. With `D(x)=\{q∈Q:q<x\}` and `U(x)=\{q∈Q:x<q\}`, define
\[
M_d:=L_d(D(x))<x<L_d(Q-D(x)),\qquad
M_{d+1}:=L_d(Q-U(x))<x<L_d(U(x)).
\]
Both restrict to `L_d` on `Q` and are linear extensions of `P` (elements of `D` precede `x`; elements of `U` follow `x`; all remaining elements are incomparable to `x` and may lie on either side). For every `y` incomparable to `x`, `M_d` places `x<y` and `M_{d+1}` places `y<x`, so the `d+1` extensions realize `P`; hence `\dim(P)≤d+1`.

**(iii) Width upper bound.** For every finite poset, `\dim_{OM}(P)≤w(P)` (Dilworth–Hiraguchi; `[P]` Trotter Lemma 5.4 p.77, `[S]` Encyclopedia). It gives a monotone upper capacity: adding comparabilities that shrink width caps dimension, but does not fix its value; exact `S_3` has width `3=dim`, `C_3` width `3` but dim `2`, so width does not determine dimension.

**(iv) Metric-doubling proxy vs diameter reversal.** For a connected simple undirected carrier, `\lambda_{1/2}(G)=\max_v|B_1(v)|=\Delta+1`. Adding edges on fixed vertices cannot increase any graph distance (diameter nonincreasing) and cannot decrease `\Delta`, hence `\lambda_{1/2}` is nondecreasing. Exact `P4→K4` (add all missing edges): diameter `3→1`, `\lambda_{1/2}:3→4`. Low diameter does not imply low doubling: `K6` has `D=1`, `\lambda_{1/2}=6`, while `P6` has `D=5`, `\lambda_{1/2}=3` (and all-scales `\lambda(K_n)=n`, `\lambda(P_n)≤3`, W8-J Prop. J5.3 `[I]`). No spatial-dimension reading is made.

**(v) Matched-coarse-parameter opposite deletion responses.** `K6` and `star6` both have `N=6`, `\Delta=5`, diameter `≤2`; deleting vertex `2` from `K6` leaves `d(0,1)=1`, whereas deleting the center `0` from `star6` makes `d(1,2)=\infty`. `P6` and `C6` both have `N=6`, `\Delta=2`; deleting vertex `1` disconnects endpoints in `P6` (`d(0,5)=\infty`) while `C6` keeps `d(0,3)=3`. Thus `(N,\Delta,D)` does not determine deletion response; A5 regularity class is load-bearing.

**(vi) Response sign calculus (declared elementary interventions).** Symbols: `+` nondecreasing, `-` nonincreasing, `0` unchanged by hypothesis, `±` no fixed sign (exact witnesses), `?` not determined without additional class.

| intervention (declared class) | `\chi_L` reachability | `d_c` min cost | `T_{\rm op}` max duration | `\mathrm{comp}` / `h` | `w` | `\dim_{OM}` | graph diameter `D` | `\lambda_{1/2}` |
|---|---|---|---|---|---|---|---|---|
| fixed carrier, `\kappa_s≥0`, activity increase | `0` | `+` | `0` | `0` | `0` | `0` | weighted `D` may `+` | unweighted unchanged |
| add elementary link on fixed `X` | `+` | `-` | `+` | `+`/`+` | `-` | `±` (`A_6→S_3→C_3`) | `-` | `+` |
| delete elementary link on fixed `X` | `-` | `+` | `-` | `-`/`-` | `+` | `±` | `+` | `-` (if `Δ` drops) |
| add new event/vertex + declared links | old pairs `+`; new pairs `+` | old reachable `-`/same; new may appear | old `+` maybe | `+`/`+` | `±` (isolated event rises width) | `+` by `0` or `1` (2.11) | `±` (relay vs pendant) | `?`/`±` |
| delete event/vertex | old pairs `-` | old `+`/`\infty` | old `-` | `-`/`-` | `±` | `-` by `0` or `1` | `±` | `?` |
| gradient cost shift `w=d\phi` | `0` | `\phi(y)-\phi(x)` exactly | `0` | `0` | `0` | `0` | weighted `±` | unweighted `0` |
| symmetric undirected cost increase | `0` | `+` | `0` | `0` | `0` | `0` | `+` | `0` |
| repair/replacement by template | state-dependent | restores state invariants if template exact | event-history changes | history `+` | history `?` | history `+` by events | restores iff state quotient | restores iff state quotient |
| uniform subdivision `k` | `0` on named events | path distances between named original events scale by `k` | path lengths scale | order isomorphic | 0 | order isomorphic | path distances scale | may change |

Rows "add/delete link" use same event/vertex set and positive added links; "add event/vertex" is not covered by simple monotonicity for `d` on all pairs (new vertex can increase diameter; W8-J relay witnesses `[I]`). Cells marked `±`/`?` have exact witnesses in this note/lab or W8-J; cells `+/-/0` are proved by the elementary monotonicity arguments above plus fixed-`L` invariance. This table is a classification of the declared elementary interventions, not an exhaustive classification of arbitrary graph surgery.

**Proof.** (i) Reachability/cost/duration/comparability/height/width monotonicities: a simple path of `L` remains a simple path of `L'`; any path using an added positive link has cost at least the retained path; longest simple path cannot shrink; comparability accumulates; chains/antichains monotone. Dimension non-monotonicity witnesses as cited. (ii) as above. (iii) cited standard theorem; verified on all `219` labeled posets on `4` points. (iv) shortest distances cannot increase when edges are added; max degree cannot decrease; half-scale cover identity in W8-J convention. (v) direct distance computations. (vi) each row follows from the applicable proof; the gradient row is G2(ii); the subdivision row is the scaling of link counts; the repair row is G7/A4. ∎

**Finite corroboration `[E]`.** All `219` labeled posets on `4` points enumerated: dimension histogram `{1:24, 2:195}`; `\dim≤w` verified for all `219`; the single-event inequality `\dim(P-\{x\})≤\dim(P)≤1+\dim(P-\{x\})` verified for all `219×4` pairs. `S_3` `48` extensions/no `2`-realizer/explicit `3`-realizer; `C_3` `36` extensions/`2`-realizer; `A_6` `2`-realizer. Sign witnesses: redundant link `0→2` added to `0→1→2` leaves comparability `3→3`, reachability identical, `d(0,2):2→1`, `T(0,2):2→2`; adding new event `3` with `2→3` gives reachability `∞→3`, `d(0,3):∞→3`, `T:∞→3`, comparability `3→6`, height `3→4`. Metric table: `P4` diameter `3`, half-cover `3` → `K4` diameter `1`, half-cover `4`; `K6` diameter `1`, half-cover `6`; `P6` diameter `5`, half-cover `3`. Matched pairs: `K6` delete `2` gives `d(0,1)=1`; `star6` delete center gives `d(1,2)=\infty`; `P6` delete `1` gives `d(0,5)=\infty`; `C6` delete `1` gives `d(0,3)=3`.

---

## 3. Axiom refinement, no-go synthesis, and axiom-dropping witnesses

### Proposition G7 (Conditional universality and exact axiom-dropping)

**Hypotheses:** the refined A1–A7 of §1.3. Conclusions G1–G6 hold in the stated declared classes. Conversely, for each hypothesis there is an exact finite witness showing that the corresponding conclusion fails when it is not supplied:

| dropped / perturbed hypothesis | exact witness (`[E]`/`[H]`) | consequent failure |
|---|---|---|
| **A1** functional semantics | redundant link `0→2` on chain `0→1→2`: reachability unchanged, `d(0,2):2→1`, `T(0,2):2→2`; W8-J J1.2–J1.4 `[I]` gives access/cost/duration distinctness on the same interval | no single "response of the structure" independent of chosen functional |
| **A2** coupling map | one-link carrier `X=\{0,1\}`, same named support on `e`: availability removal gives unreachable/`∞`; additive `\kappa=1` gives `d=2`; `\kappa=0` gives `d=1`; gradient vs non-gradient changes conservation | "the response of structure `s`" is undefined without declared `\kappa_s` or support map; the carrier does not infer coupling from persistence |
| **A3** refinement/gauge | `P6` subdivisions `k=1,2,3`: `N=6,11,16`, `d(0,5)=5,10,15`, global link-profile response `5,10,15`; potential shift `\phi\mapsto\phi+c` leaves `\phi(y)-\phi(x)` unchanged but absolute `\phi` unobservable | absolute distance/response magnitudes are presentation-relative; no intrinsic response per unit without scale convention |
| **A4** state vs history | repair state equal; graph edges/distance/diameter restored (`P6`, `d=5`); history event poset `1` event vs `3`-chain: height `1` vs `3`, comparables `0` vs `3` | "geometry restored by repair" has different truth values for state quotient vs full event history; requires declared coarse-graining |
| **A5** regularity class | `K6` vs `star6` (`N=6,\Delta=5,D≤2`): deletion leaves `d=1` vs `\infty`; `P6` vs `C6` (`N=6,\Delta=2`): deletion `\infty` vs `3`; `K6` vs `P6` diameter `1` vs `5`, half-cover `6` vs `3` | coarse data `(N,\Delta,D)` do not determine deletion or dimension response; no universal law across all finite carriers |
| **A6** dynamics | one-link carrier, `\kappa=1`, snapshot activity `a_0=1` gives `d=2` in both worlds; decay law gives `a_1=0`, `d=1`; persist law gives `a_1=1`, `d=2` | one-step response does not determine response history; update law/conservation/A6 is an independent input |
| **A7a** common coupling across types | profiles `\kappa=0,1,2` yield responses `0,1,2` on the one-link carrier; same `\kappa` under different names yields identical responses | universal coupling across kinds of persistent structure is an A7a declaration, not a consequence of A1/A2; distinct profiles separate |
| **A7b** observer access/inference | `P8` far chord `(4,7)`: `V_2(0)` unchanged, external `d(0,7):7→5`, diameter `7→6`; internal order view chain3 vs chain3+isolated equal at radius `1` while external `\dim_{OM}:1→2` | internal and external response functionals differ; any inference map `I(V_R)` is blind to outside-cone external response; observer map must be declared |

**Allowed synthesis statement.** Under A1+A2+A7a with additive fixed-carrier coupling, the positive response theory is exactly: concavity/monotonicity/derivatives and the detour-clamp law (G1), gradient-only conservation and path independence (G2), profile identity/context separation (G3), and non-additivity outside the gradient subclass (G4). Adding A3's refinement/gauge fixes response magnitudes and the potential gauge; adding A4 selects state vs history; adding A5 restricts the carrier class; adding A6 supplies dynamics; adding A7b fixes the observer response functional. Under these hypotheses, universal-response statements are valid **within the declared class only**. Without A1–A7, no universal response law follows; the exact witnesses above refute each short-cut.

**No connectivity-as-curvature.** Every object in this note is a finite graph/poset/incidence/cost functional. `\lambda`, `\lambda_{1/2}`, `\dim_{OM}`, `\Delta d`, `T_{\rm op}`, cycle rank, and gradient potentials are declared operational/combinatorial quantities. The graph Helmholtz decomposition (G2) is linear algebra of the incidence matrix, not a Lorentzian metric or physical curvature; the potential class is a declared conservative coupling subclass, not a physical field equation; variation of graph connectivity, diameter, doubling or order dimension is not physical curvature. No Lorentzian signature, Einstein equation, quantum-gravity, agency or evolutionary-selection claim is made. The W8-J curvature disclaimers and its list of incompatible curvature notions (`[P]` Ollivier, Benincasa–Dowker, Nardelli et al.; `[I]` D1/D3) remain in force unchanged.

---

## 4. What advances beyond W8-J, and what does not

| W8-J result (`[I]`) | W9-G advance |
|---|---|
| Accessibility/cost/duration are distinct (J1) | Explicit response functionals; sign calculus G6(vi); redundant-link/`P5` witnesses reproduced and indexed to A1 |
| Order dimension non-monotone (J2) | New event-addition Lipschitz bound `0≤\dim(P+x)-\dim(P)≤1` and `\dim(P-\{x\})≤\dim(P)≤1+\dim(P-\{x\})` (G6(ii)); width bound and full `219`-poset `n=4` verification; `A_6→S_3→C_3` re-verified |
| Internal/external horizon, state/history repair (J3) | Exact visibility criterion (2.9), exact radius lemma (2.10) with `C6` strict witness, general inference factorization, and internal order-dimension witness chain3 vs chain3+isolated (G5) |
| Fixed/adapting/inferred non-determination (J4) | Coupled carrier model, explicit observer-indexed response functionals, and G5 factorization theorem; fixed-carrier envelope/derivative G1 makes activity response positive and exact |
| No universal deletion/relay response; matched `(N,\Delta)` and doubling reversal (J5) | Matched pairs re-verified at `N=6`; A5 axiom-dropping table; positive conditions A1–A7 under which response is determined; exact half-scale monotonicity vs diameter reversal G6(iv) |
| A1–A7 needed for universal response/curvature (J6) | Refined formal A1–A7 with exact dropping witnesses, positive theorems G1–G6, and an explicit conditional-universality statement (G7) |

**What is genuinely new relative to W8-J.** (1) Positive response laws: envelope/derivative/detour-clamp (G1); gradient-conservation equivalence and cycle-space/Helmholtz decomposition (G2); profile-identity/context separation (G3); non-additivity witnesses (G4); visibility criterion/radius lemma/inference factorization (G5); event-addition Lipschitz bound for order dimension (G6(ii)). (2) An exact answer to "common fabrication": common coupling across diverse persistent structure types is precisely A7a (all types mapped into one declared κ-algebra), after which G3 makes response depend only on profile and context; it is not derived from persistence or carrier geometry. (3) No-go for a universal response without A1–A7, now with per-axiom exact finite witnesses. (4) Exact finite lab with independent checker.

**What does not advance.** The lane does not supply an endogenous dynamics for `κ_s`, does not derive the coupling profile from a persistent structure's internal rule, does not construct a learning/inference map, does not prove any asymptotic response law beyond the elementary finite statements, and does not produce a physical lift. The positive results are conditional on declared A1–A3/A7a; the conservation theorem is discrete cohomology, not a conservation law of physics.

---

## 5. Finite lab evidence (`[E]`)

Directory: `experiments/computation_as_spacetime/wave9/W9_G_dynamical_coupling/`.
Producer `w9g_lab.py` writes `results.json` deterministically; `checks: 7/7` top-level groups true, `all_checks_pass=true`; independent `tests/test_w9g_lab.py` does not import the producer and rebuilds carriers, paths, views, posets, ranks and certificates (`Ran 9 tests ... OK`, including a directed reachability-qualifier regression for Cor. G1.1); repeated producer runs under `PYTHONHASHSEED=1,2` are byte-identical; no `random`/`time`/`datetime` imports; `results.json` SHA-256 `ab301c6c8fccc598ea0a8f4a799d2f1b2833a383e81be744024d2af226281fdc`.

### 5.1 Envelope/conservation/context tables

- **`parallel2`** (`0→1→3`, `0→2→3`, unit baseline): `d(0,3)` at `(a_s,a_t)=(0,0),(1,0),(0,1),(1,1)` is `2,2,2,3`; single clamp responses `0,0`, joint `1`.
- **Rational triangle** (`(0,1)=(1,2)=1`, `(0,2)=3/2`): `d(0,2)(a)=3/2,7/4,2,2,2,2,2` at `a=0,1/4,1/2,3/4,1,3/2,2`; concave; right derivative at `0` = `1`, left derivative at `1` = `0`; clamp for `t=3/2` gives `1/2`.
- **`P5` bridge** (middle edge): all `12` cross ordered pairs response `1`, all `8` same-side ordered pairs response `0`.
- **Gradient/cycle**: `18` strongly connected `3`-vertex digraphs, `2970` profiles tested, gradient⇔zero simple directed cycle sums in all `2970` (`2838` non-gradient); `C3` `\phi=(0,1,2)` baseline `10` satisfies (2.7) on all pairs; bidirected square preserves optimal path sets; symmetric `+1` on every bidirected edge gives 2-cycle sum `2`; ranks `P5/C4/K4/K3,3`: incidence `(4,3,3,5)`, circulation `(0,1,3,4)`; DAG diamond path sums `[3]` vs `[3,4]`.
- **Structure profiles/context:** one-link carrier responses (relative to `a=0`) at activity `0,1,2`: `(0,0,0)`, `(0,1,2)`, `(0,2,4)` for `\kappa=0,1,2`; distances at `a=0,1,2` are `(1,1,1)`, `(1,2,3)`, `(1,3,5)`; context responses bridge `1`, triangle-on-shortest `1/2`, triangle-off-shortest `0`.
- **Non-additivity:** `saturation` `d(0,3)` at `(0,0),(2,0),(0,2),(2,2)` is `1,3,3,3`; gradient two-structure additivity holds on `C3` for all `9` activity pairs.

### 5.2 Observer and order/dimension evidence

- **Visibility criterion:** `P6`, root `0`, `R=2`, `B_2=\{0,1,2\}`: all `6` vertex-label toggles and all `5` edge-weight changes match (2.9) exactly.
- **`P8` horizon:** far chord `(4,7)` leaves `V_2(0)` unchanged while external `d(0,7):7→5`, diameter `7→6`; in-cone chord `(0,2)` changes `V_2(0)`, `d(0,2):2→1`.
- **Radius lemma:** `P6` implication (2.10) verified for all radii/pairs; `C6` strict witness `R=2,(2,4)`: full `2`, induced ball `4`.
- **Internal order:** chain3 (1 extension, dim1) vs chain3+isolated (4 extensions, dim2; `(3,0,1,2)` and `(0,1,2,3)` realize it); radius-1 rooted view identical.
- **`n=4` posets:** `219` labeled posets; dimension histogram `{1:24,2:195}`; width bound and single-event Lipschitz bound hold for all `219×4`; `S_3` `48` extensions/no pair/3-realizer; `C_3` `36` extensions/2-realizer; `A_6` two reverse orders; `S_3` height2 width3 comp6/15, `C_3` height2 width3 comp9/15.
- **Signs/metric:** redundant link reachability equal, `d(0,2):2→1`, `T:2→2`; chain event addition reachability `∞→3`, `d:∞→3`, `T:∞→3`, comparability `3→6`, height `3→4`; `P4→K4` diameter `3→1`, half-cover `3→4`; `K6` vs `P6` diameter `1` vs `5`, half-cover `6` vs `3`; matched `K6/star6` deletion `1` vs `∞`; `P6/C6` deletion `∞` vs `3`.
- **Axiom witnesses:** subdivision `k=1,2,3`: `N=6,11,16`, `d=5,10,15`, global link response `5,10,15`; coupling-map distances `1,2,∞`; repair history `[1,3]` events, heights `[1,3]`, comparables `[0,3]`, graph diameter restored `5→5`; dynamics snapshot `2`, decay `1`, persist `2`; same-profile `A7` identical and different-profile separated.

**What the lab does not show.** No infinite-family or asymptotic claim is inferred from finite windows; the analytic proofs are in G1–G6. The exhaustive cycle check is only for strongly connected `3`-vertex digraphs and `w∈\{-1,0,1\}^{|L|}`; the `n=4` poset census is only `219` labeled posets; the observer computations are on `N≤8` carriers with radius `≤5`; the dynamics witness is a two-step toy law. The lab does not construct or discover coupling profiles from local rules.

---

## 6. Failures, limits, residual risks, open items

1. **No physical claim `[O]`.** The positive theory is conditional on declared A1–A3/A7a; `\kappa_s` is a supplied source-to-link map, not derived from an internal structure rule, persistence, repair or computation. Gradient conservation is discrete graph cohomology; cycle rank/Helmholtz decomposition and potential shifts are not physical curvature or a field equation. No claim of Lorentzian signature, Einstein dynamics, quantum gravity, agency, selection or spacetime dimension is made.
2. **No endogenous coupling selection `[O]`.** A7a says all structure types use one declared κ-algebra; the lane does not prove that any local rule, repair mechanism, memory block, clock or relay necessarily induces a common κ, nor that repeated interactions drive profiles toward a common law. This is the main missing dynamical bridge (W8-J's A2/A6 remain the frontier).
3. **No dynamics / history law `[O]`.** G1–G5 are one-step response kinematics. The A6 toy shows snapshot response does not determine history; no update law, conservation law, or action principle is derived. A4 state/history split is exact but abstract; no local-rule implementation of damage/repair tracks both state quotient and event-order geometry.
4. **Regularity and scope limits.** G1/G2/G4 are for finite fixed carriers with additive coupling; G2's path-independence equivalence is stated for strongly connected carriers (DAG diamond and general forward implications qualified). G5's exact radius lemma is unweighted; weighted carriers require a hop-length bound (or the declared hop ball). G6's sign table covers declared elementary interventions, not arbitrary graph surgery; `±/?` cells are not classified for arbitrary classes. The `n=4` poset census and `3`-vertex exhaustive cycle check are bounded; no general impossibility is inferred from them.
5. **Non-additivity vs universal response.** G4 shows joint response is not additive outside the gradient class, and G3 shows same profile shape has context-dependent magnitude. Any future claim of a universal response across kinds of organization must first specify the coupling profile class and carrier regularity; otherwise the exact witnesses here apply. Conversely, within the gradient class G2 gives an exact universal endpoint law; this is a genuine positive theorem but only for a declared conservative subclass, and it is a mathematical conservation relation, not a physical one.
6. **Observer/inference limits.** The internal observer is a rooted induced view `V_R(o)` with a declared inference map `I`, not a learning agent; no optimality or uniqueness of `I` is claimed. The visibility criterion is exact for fixed topology; for adapting topology only the trivial induced-view equality statement (and outside-cone sufficient conditions) is claimed, not a full classification of visibility under all possible edge/vertex insertions.
7. **External read depth.** Lim, Gajjar–Radhakrishnan, Trotter, and Barrera-Cruz et al. were read at the cited sections/equations/theorems this pass; Encyclopedia of Mathematics is secondary `[S]`. W8-J's external ledger (Surya, Benincasa–Dowker, Ollivier, Knuth–Bahreyni, Le Maitre–Perche, Nardelli et al., Linial et al., Rideout–Sorkin, Bombelli–Henson–Sorkin, Konopka et al., Forman) is inherited `[I]` and not re-fetched; no new physical or priority claim is based on it. Original Hiraguchi 1951 and Dushnik–Miller 1941 were not fetched full; the needed statements are established in Barrera-Cruz et al. Theorem 3.1 and Trotter Lemma 5.4 / §5.1.1, with self-contained proof of Theorem 3.1's construction included.
8. **No novelty claim** for: parametric shortest-path lower-envelope concavity/piecewise-linearity (Gajjar–Radhakrishnan §1; earlier Gusfield/Dean/Carstensen cited there), graph Hodge/Helmholtz decomposition (Lim), Hiraguchi single-point and width bounds (Trotter/Barrera-Cruz et al.), Dushnik–Miller dimension, or W8-J's counterexamples. The lane's contribution is the operational response calculus, the exact multi-activity envelope/derivative/detour clamp, the conditional gradient-conservation theorem in the carrier-response setting, the profile-identity/context separation, the observer visibility/radius/factorization theorem, the exact axiom-dropping table, and the independent finite lab.

---

## 7. External primary-source ledger (this pass)

1. `[P]` L.-H. Lim, “Hodge Laplacians on Graphs,” *SIAM Review* **62**(3):685–715 (2020), DOI `10.1137/18M1223101`, PDF `https://www.stat.uchicago.edu/~lekheng/work/hodge-graph.pdf`. Read: abstract; §2.2–2.3 (cohomology, Hodge decomposition eq. (2.6), Theorem 5.2 statement); §3.2–3.3 (alternating 1-cochains/edge flows; grad, curl, div definitions; eq. (3.2) `curl grad=0`; eq. (3.3) `div=grad*`; Theorem 5.7); §3.4 Helmholtz decomposition eqs. (3.5)–(3.6), Table 2 (“conservative = im(grad)”), Example 3.2 (on `C_4`, curl-free flow need not be a gradient because of harmonic circulation), pp. 690–695; §5.1 Theorem 5.2 proof pp. 700–701. Used for the gradient/circulation/Hodge dictionary; our “zero oriented cycle circulation” criterion is the graph 1-cochain coboundary condition `w∈im(grad)`, distinguished from Lim's triangle-clique `curl`.
2. `[P]` K. Gajjar, J. Radhakrishnan, “Parametric Shortest Paths in Planar Graphs,” arXiv:1811.05115v3 [cs.CC], 39 pp. (2019), DOI `10.48550/arXiv.1811.05115`, HTML `https://arxiv.org/html/1811.05115v3` (abstract page `https://arxiv.org/abs/1811.05115`). Read: Abstract; §1 Introduction, equation `\mathcal C(\lambda)=\min_P\mathcal C(P)(\lambda)` and Figure 1 description (“piece-wise linear lower envelope” of linear path costs); remarks citing Gusfield (1980), Dean, Carstensen, Mulmuley–Shah for prior parametric shortest-path bounds. Used only as prior art for pointwise-min-affine concavity/piecewise-linearity; no theorem number/page numbers available in HTML, section/figure/equation locators recorded.
3. `[P]` W. T. Trotter, “Dimension for Posets and Chromatic Number for Graphs,” in *50 Years of Combinatorics, Graph Theory, and Computing*, CRC Press (2019; some records 2020), Chapter 5, pp. 73–96; PDF `https://trotter.math.gatech.edu/papers/149-Dimension_and_chromatic_number.pdf`. Read: §5.1.1 pp. 73–75 (Dushnik–Miller dimension definition; monotonicity, `\dim=1` iff chain, disconnected-poset formula `\dim(P)=\max\{2,\max_i\dim(Q_i)\}`, standard examples `S_d`, `\dim(S_d)=d`; **Lemma 5.4** `\dim(P)≤width(P)`; **Lemma 5.5**; **Theorem 5.2** `\dim(P)≤⌊n/2⌋` for `n≥4`). Used for order-dimension background, width bound, disconnected formula and standard example.
4. `[P]` F. Barrera-Cruz, T. Prag, H. C. Smith, L. Taylor, W. T. Trotter, “Comparing Dushnik–Miller Dimension, Boolean Dimension and Local Dimension,” *Order* **37**:243–269 (2020), DOI `10.1007/s11083-019-09502-6`, PDF `https://trotter.math.gatech.edu/papers/150-Comparing_Dushnik_Miller.pdf`. Read: §1 pp. 243–245 (definitions of dimension, realizer, standard example, Boolean/local dimension); §3 pp. 249–250, **Theorem 3.1** (Hiraguchi: `\dim(P)≤1+\dim(P-\{x\})`) and its full proof (the `M_1,\dots,M_{d-1},M_d,M_{d+1}` construction reproduced in G6(ii)); p.250 §3.1 Dilworth width bound discussion. Used for the event-addition Lipschitz bound.
5. `[S]` “Dimension of a partially ordered set,” *Encyclopedia of Mathematics*, URL `https://encyclopediaofmath.org/wiki/Dimension_of_a_partially_ordered_set` (read this pass). Secondary article: definition of linear extension/dimension, width/height, Dilworth decomposition, Hiraguchi `dim(P)≤width(P)`, references Dushnik–Miller (1941, DOI `10.2307/2371374`), Hiraguchi (1951, *Sci. Rep. Kanazawa Univ.* **1**, 77–94), Szpilrajn (1930), Kelley–Trotter (1987). Used only as secondary cross-check; the width bound and single-point bound are cited from primary Trotter sources above.
6. `[I]` Inherited internal primary/geometry ledger read this pass via `W8-J_dynamical_geometry.md`, `W8-C_task_language_geometry.md`, `W6-C_uniform_geometry.md`, `D4-operational-metrics.md`: W8-J §1.1–1.3 definitions, Propositions J1–J6 and its primary reads (Surya 2019 Theorem 2.1/Eq. (7); Benincasa–Dowker Eqs. (2)–(14); Ollivier Definition 3/Examples 4,8,15; Knuth–Bahreyni Sects. II–IV; Le Maitre–Perche; Nardelli–Proietti–Widmayer; Linial–London–Rabinovich Theorem 3.2(6); Rideout–Sorkin; Bombelli–Henson–Sorkin; Konopka–Markopoulou–Severini; Forman `[R]`); W8-C's six-stratum classification and `P`-stratum/order-dimension background; W6-C supplied-metric/A4 conventions and repair blow-ups; D4 operational primitives M1–M4. Not re-fetched this pass; no new external claim is attributed to them.

---

## 8. Evidence ledger (what is proved vs inherited)

| # | Claim | Status / hypotheses | Evidence |
|---|---|---|---|
| 1 | Response functionals of persistent structures on reachability/cost/duration/route/order/dimension are distinct and observer-indexable | definitional + G6(vi); A1 declared | §1.1–1.2; lab `[E]` |
| 2 | Envelope concavity/piecewise-linearity, nonnegativity monotonicity, directional derivatives (2.2) and step bounds (2.3) | `[H]` A1+A2 finite fixed carrier positive costs | G1(i)–(ii); lab `[E]` |
| 3 | Detour-clamp exact response (2.4)–(2.5) and bridge/cut response `t` for reachable crossing pairs (unreachable pairs undefined) | `[H]` A1+A2, at-most-once support; bridge/cut; reachability qualifier | G1(iii), Cor G1.1; lab `[E]` |
| 4 | Path-independence ⇔ gradient ⇔ zero oriented cycle circulation (strongly connected; forward implications general); gradient response endpoint law (2.7), route/order/accessibility unchanged | `[H]` A1+A2; strong connectivity for equivalence; DAG diamond qualified | G2(i)–(ii); lab `[E]` exhaustive `18×` profiles |
| 5 | Helmholtz/cycle-space dimensions `(n-1, m-n+1)`; symmetric undirected profile never a nonzero gradient | `[H]` linear algebra; `[P]` Lim Hodge decomposition | G2(iii)–(iv); lab `[E]` ranks |
| 6 | Response profile determined by coupling profile `\kappa_s` and carrier context; equal `\kappa` identical response, distinct `\kappa` separated; same shape different context different magnitude | `[H]` A1+A2 | G3; lab `[E]` |
| 7 | Common coupling across structure types = A7a declaration; not derived from persistence | `[D]`/`[H]` consequence of G3 | §3; G7 |
| 8 | Non-additivity: synergy `0+0→1` and saturation `2+2→2`; gradient class additive | `[H]` A1+A2; exact witnesses | G4; lab `[E]` |
| 9 | Fixed-topology visibility criterion (2.9); outside-cone invisibility and `I(V_R)` factorization | `[H]` declared view class | G5(i)–(ii); lab `[E]` exhaustive `P6` |
| 10 | Unweighted radius lemma (2.10), sufficient not necessary; `C6` strict witness | `[H]` | G5(iii); lab `[E]` |
| 11 | Internal rooted order view does not determine external `\dim_{OM}` (chain3 vs chain3+isolated) | `[H]`/`[E]` | G5(iv); lab `[E]` |
| 12 | Relation-addition monotonicities; order dimension non-monotone `A_6→S_3→C_3` `2→3→2` | `[H]`/`[E]`; `[I]` W8-C/W8-J | G6(i); lab `[E]` |
| 13 | Single-event order-dimension Lipschitz bound `\dim(P-\{x\})≤\dim(P)≤1+\dim(P-\{x\})` | `[H]` proof; `[P]` Barrera-Cruz et al. Thm 3.1 | G6(ii); lab `[E]` all `219×4` |
| 14 | Width bound `\dim≤w`; does not determine dimension (`S_3` vs `C_3`) | `[P]` Trotter Lemma 5.4; `[E]` | G6(iii); lab `[E]` all `219` |
| 15 | Half-scale cover `\lambda_{1/2}=\Delta+1` nondecreasing under edge addition while diameter nonincreasing; `K6/P6` reversal | `[H]`/`[E]`; W8-J all-scales `[I]` | G6(iv); lab `[E]` |
| 16 | Matched `(N,\Delta)` opposite deletion response (`K6/star6`, `P6/C6`) | `[E]`; W8-J `[I]` | G6(v); lab `[E]` |
| 17 | A1–A7 refined; exact axiom-dropping witnesses and conditional universality only | `[H]`/`[D]`; all witnesses `[E]`/`[I]` | §1.3, §3, G7; lab `[E]` |
| 18 | No physical curvature/dimension/quantum-gravity/agency/selection claim; graph response not curvature | standing constraint | §3, §6 |

---

## 9. Files, commands, validation

**Created (only these, Wave-9):**
- `notes/computation_as_spacetime/wave9/W9-G_dynamical_coupling.md` (this note)
- `experiments/computation_as_spacetime/wave9/W9_G_dynamical_coupling/w9g_lab.py`
- `experiments/computation_as_spacetime/wave9/W9_G_dynamical_coupling/results.json`
- `experiments/computation_as_spacetime/wave9/W9_G_dynamical_coupling/tests/test_w9g_lab.py`
- `experiments/computation_as_spacetime/wave9/W9_G_dynamical_coupling/README.md`

**Commands run (from `/home/erikg/causal-fabric`):**
```bash
PYTHONDONTWRITEBYTECODE=1 python3 experiments/computation_as_spacetime/wave9/W9_G_dynamical_coupling/w9g_lab.py
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s experiments/computation_as_spacetime/wave9/W9_G_dynamical_coupling/tests -p 'test_*.py' -v
sha256sum experiments/computation_as_spacetime/wave9/W9_G_dynamical_coupling/results.json
```

**Recorded.** Producer: `checks: 7/7` (all groups true, `all_checks_pass=true`), `results.json` SHA-256 `ab301c6c8fccc598ea0a8f4a799d2f1b2833a383e81be744024d2af226281fdc`; repeated producer runs under `PYTHONHASHSEED=1,2` byte-identical. Independent test suite: `Ran 9 tests ... OK` (does not import producer; independent graph/path/view/poset/rank rebuilds, including directed bridge reachability qualifier). No prior file modified; no commit; no staged files.

**Scope statement.** Exact finite computations and symbolic proofs only; no asymptotic or physical curvature/dimension/quantum-gravity claim; no novelty claimed for parametric shortest-path lower envelopes, graph Hodge/Helmholtz decompositions, Hiraguchi/width poset bounds, or W8-J counterexamples.
