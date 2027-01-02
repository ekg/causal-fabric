# W8-J — Dynamical geometry: response of accessibility, cost, distance and order geometry to persistent structures

**Program:** *Computation as Spacetime*, Wave 8, lane W8-J.
**Evidence labels:** `[P]` primary source read this pass (section/definition/theorem stated); `[A]` abstract/metadata only; `[R]` bibliographic/secondary record; `[I]` inherited from a prior internal note read in full this pass; `[H]` proved or exact derivation here; `[E]` exact finite computation in `experiments/computation_as_spacetime/wave8/W8_J_dynamical_geometry/` (`results.json`, independent `tests/`); `[B]` boundary/counterexample; `[O]` unresolved.

**Read this pass:** `DIRECTION.md`; `COMPUTATION_AS_SPACETIME_PROGRAM.md` (orientation reference); `notes/computation_as_spacetime/orientation.md`; `notes/computation_as_spacetime/wave8/WAVE8_BRIEF.md`; `W6-C_uniform_geometry.md`; `W7-B_realization_fibers_nonforcing.md`; `W7-K_cross_disciplinary_transfer.md`; `SYNTHESIS_WAVE7.md`; Wave-1 `D1-order-to-metric.md`, `D3-curvature-horizons.md`, `D4-operational-metrics.md`; Wave-2 `T2_resource_forcing_geometry.md` (excerpts); Wave-3 `T5_dimension_dictionary_sustained_geometry.md` (excerpts). External sources are listed with exact locators in §5. Only this note and the new Wave-8 lab directory listed in §7 were created; no prior file was modified; no commit.

---

## 0. Orientation record (per `AGENTS.md`, citing `DIRECTION.md`)

1. **Conceptual question from `DIRECTION.md`.** Cutting direction 4 asks for controlled models of how causal accessibility, communication cost, operational distance and causal/order geometry respond when persistent structures or activity are **added, deleted, repaired or changed**; how geometry measured by an **external observer** differs from geometry **internal** to the evolving organization; and how fixed, adapting and inferred geometry compare on geometric versus non-geometric low-diameter carriers. It asks for exact invariants/counterexamples and for the additional axioms needed before a universal response/curvature statement could be made. `DIRECTION.md` explicitly says not to identify arbitrary graph connectivity changes with physical curvature, and not to equate fast global communication with spatial dimension.
2. **Alternative explanations and assumptions held open.** (i) Directed event order `(X,\preceq)` with elementary link set `L` and path costs as the causal/operational layer; (ii) undirected supplied carrier graph `G=(V,E)` with unit or declared weights as the communication/distance layer; (iii) persistent structures as finite named objects (vertices, edges, blocks) with `present/absent/damaged/repaired/active/inactive` status and a declared attachment map; (iv) external observation as the full carrier plus full intervention history; (v) internal observation as the rooted causal view / radius-`R` causal cone of an embedded locus; (vi) geometry as a declared inference map `I(Obs)` rather than an intrinsic possession of an observer; (vii) fixed carrier plus activity change, adapting carrier, and inferred geometry as three separate model classes. No primitive global clock, foliation, metric, dimension, lattice, topology, physical substrate or quantum-gravity claim is installed; graph metrics and poset orders are supplied representations. `DIRECTION.md`'s separation of observable behaviour/interventions, causal realization and geometric representation is kept throughout.
3. **What counts as conceptual advance, boundary result, or failure.** *Advance:* exact finite models and propositions that locate which response quantities are determined by which structures, and an explicit list of axioms separating kinematics of response from Lorentzian/curvature physics. *Boundary:* exact non-determination witnesses (same carrier different operational cost; same internal view different external geometry; same Hasse graph different order geometry; same causal order different cost; repair restoring state but not history), non-monotonicity of order dimension, matched-`(N,\Delta)` opposite deletion responses, and the diameter/doubling reversal. *Failure:* inferring a universal response law from `N,\Delta,D`; treating an external graph metric as an internal/emergent geometry; claiming low diameter is low dimension; claiming that repair restores event-order geometry; or presenting graph connectivity change as physical curvature.
4. **Avoiding proxy progress.** Theorem, test and check counts are audit evidence only. The load-bearing content is the exact model, the non-determination and no-universal-response counterexamples, the monotonicity/non-monotonicity classification, the horizon/repair split, and the explicit extra-axiom ladder. The finite lab is corroboration on declared finite windows, not an asymptotic or physical claim.
5. **Unresolved questions and possible redirection.** No universal coupling or field equation is derived; no representation-invariant intrinsic response functional is identified; internal inference is modeled only by declared rooted views, not by learning or adaptation; no dynamic causal-set or expander response beyond exact finite windows; no relation to the Wave-8 constructional-dependence question is established. If a later lane wants a "common fabric response" theorem, it must first name the operational link/cost semantics, the structure-to-carrier coupling map, the scale/coarse-graining, and the regularity class; otherwise the exact counterexamples here apply.

---

## 1. Model and definitions (kept explicit)

### 1.1 Finite persistent causal fabric

A **finite persistent causal fabric** in this lane is a tuple
\[
\mathcal M = (X, L, c, \mathcal P, a, \mathcal O_{\mathrm{ext}}, \mathcal O_{\mathrm{int}}),
\]
with:

- **Event/carrier set `X`** finite. In graph models `X=V(G)`; in event-order models `X` is a finite event set. The representation is supplied, not derived from a rule. The program's operator correction is kept: the complete causal fabric retains events regardless of later accessibility. Accordingly, in this lane `delete(s)` means removing a persistent structure from the **active** carrier/availability (or deactivating its links); in the event-history presentation the damage/removal event and the original event remain in the causal history, as in §J3.3. `present/absent` are active-carrier statuses, not claims that historical events cease to exist.
- **Elementary relation `L ⊆ X×X`** (directed causal links) with **cost** `c:L→\mathbb R_{>0}` (unit by default). The **causal accessibility relation** is `\preceq_L := \mathrm{TC}(L)`, the reflexive-transitive closure; `x\prec_L y` means `x\preceq_L y`, `x\ne y`. The **communication/operational cost** is
  \[
  d_c(x,y):=\inf\Big\{\sum_{e\in P}c(e):P\text{ is an }L\text{-path from }x\text{ to }y\Big\}\in[0,\infty],
  \]
  with `\infty` for no path. **Operational duration** is the max-chain analogue (D4 M2): `T_{\rm op}(x,y)` is the maximum number of elementary links in a distinguishing chain from `x` to `y`.
- **Persistent structures `P = \{s_1,\dots,s_m\}`** a declared finite family of named structures (vertex/edge/block types) embedded in `X` via a declared attachment map; **activity/status `a`** assigns each structure a state in `{present, absent, damaged, repaired, active, inactive}` and/or edge weights. A **structure intervention** is one of: `add(s)` (insert a new structure and declared links), `delete(s)` (remove it from the active carrier and make incident links unavailable; the full historical record is kept in the event-order model), `repair(s)` (insert a fresh copy with the declared boundary attachments), `change(s)` (alter status/weight without changing the carrier vertex/edge set). The finite lab compares before/after snapshots; that comparison order is external analysis bookkeeping, not a primitive global clock or an advancing present in the fabric.
- **External observer `\mathcal O_{\mathrm{ext}}`** is the full labelled carrier, full link/cost data, persistent-structure decomposition, and full intervention history. Its geometry is `\Gamma_{\mathrm{ext}}`, the declared carrier/order invariants (e.g. graph isomorphism class, diameter, distance matrix, ball profile, poset invariants, Dushnik–Miller dimension).
- **Internal observer `\mathcal O_{\mathrm{int}}(o,R)`** is the labelled rooted causal **view** of depth `R` at a locus `o` (anonymous portless rooted view for graph carriers; rooted causal cone/interval for event orders): it sees only the radius-`R` neighbourhood and local labels/states, not events outside the cone. For a declared inference map `I`, the **inferred geometry** is `\hat\Gamma_{\mathrm{int}} := I(\mathcal O_{\mathrm{int}})`. It is relative to `(o,R,I)`.
- **Response functional.** For an observable `Q` and an intervention `s`, `\Delta_Q(\mathcal M;s):=Q(\text{after})-Q(\text{before})` when `Q` takes values in an ordered set; for relational observables `\Delta` records inclusion or symmetric difference. `\infty` is allowed and is reported as `null` in the JSON lab.
- **Monotonicity language.** Relation/edge addition to a fixed event or vertex set is **positive** for reachability and non-increasing for shortest-path cost; adding a new vertex plus incident links changes the vertex set and is not covered by that monotonicity. This distinction is used repeatedly below.

### 1.2 Three geometry modes

- **Fixed carrier geometry.** `G` and its unweighted adjacency are fixed; only the status/weight field `a` (activity) changes. Carrier metric invariants remain fixed, while cost/duration observables may change.
- **Adapting carrier geometry.** `G` (or `L`) itself changes by adding, deleting, repairing or changing persistent structures; `\Gamma_{\mathrm{ext}}` may change.
- **Inferred geometry.** `\hat\Gamma_{\mathrm{int}}=I(\mathcal O_{\mathrm{int}})` for a declared observation and inference map. Two worlds with the same internal observation have the same inferred geometry by definition; an inferred geometry is **not** a function of the external geometry alone.

### 1.3 Carrier families and order-geometry quantities used

- **Carrier families:** path `P_n`, cycle `C_n`, torus `C_L\times C_L`, hypercube `Q_d`, binary heap tree `T_n` (children `2i+1,2i+2`), star `S_n=K_{1,n-1}`, complete graph `K_n`, complete bipartite `K_{a,b}`, deterministic bounded-degree low-diameter circulant `C_{16}(1,4)` (edges `\pm1,\pm4\bmod 16`).
- **Order geometry:** for a finite poset `(X,\prec)`, height `h` (longest chain), width `w` (largest antichain), comparability fraction `|{\rm comp}|/\binom{|X|}{2}`, interval/cardinality profile, and Dushnik–Miller **order dimension** `\dim_{OM}(P)` (least number of linear orders whose intersection is `\prec`). These are combinatorial order invariants, not spatial/metric dimension (W3-T5 dictionary `[I]`; W7-B `[I]`).
- **Graph-metric doubling convention.** For an integer graph metric, put
  \[
  \lambda(G):=\sup_{r>0}\ \max_{v}\ \min\{\#\text{ closed radius-}r\text{ balls covering }B(v,2r)\}.
  \]
  This is the usual cover-by-halves definition at **all** scales. We explicitly report the half-scale (`r=1/2`) cover value, which for graph metrics is `\max_v |B(v,1)|=\Delta+1`, because integer-scale-only sampling can hide the distinction (see Proposition J5.4).

---

## 2. Exact results

### Proposition J1 (accessibility, cost and duration are not one response)

Let `(X,L,c)` be finite, possibly with an elementary DAG `L`. Then:

1. **Reachability monotonicity.** If `L⊆L'` on the same `X`, then `\preceq_L⊆\preceq_{L'}`; if `L'⊆L`, then `\preceq_{L'}⊆\preceq_L`. Adding/deleting elementary links never decreases/increases causal accessibility. ∎
2. **Redundant causal link: order fixed, cost responds.** On `X=\{a,b,c\}` let `L_1=\{a\to b,b\to c\}` and `L_2=L_1\cup\{a\to c\}`. Then `\preceq_{L_1}=\preceq_{L_2}` (all three non-reflexive pairs comparable), while `d_c(a,c)=2` in `L_1` and `1` in `L_2`; `T_{\rm op}(a,c)=2` in both (the chain `a<b<c` has two links). Thus adding a relation that changes no accessibility changes the minimum signalling cost but not the maximum chain duration. Exact lab: `accessibility_cost_order.redundant_link` `[E]`.
3. **Subdivision: named order same, cost/duration change.** Compare `X=\{s,t\}` with `L=\{s\to t\}` and `X'=\{s,m,t\}` with `L'=\{s\to m,m\to t\}`. The induced reachability on the named events `\{s,t\}` is `s<t` in both, but `d_c(s,t)` and `T_{\rm op}(s,t)` change from `1` to `2`; the full order gains an event. Exact lab: `subdivision` `[E]`. More generally replacing every edge of a finite carrier by a path of `k` unit edges multiplies every finite path distance by `k` (lab: `P_6` subdivided `k=1,2,3` has endpoint distance `5,10,15`, `[E]`). Response magnitudes are therefore presentation-relative unless a scale/gauge axiom fixes the refinement.
4. **Min/max duality.** On five events `\{a,b,c,e,d\}` with cover links `a\to b,b\to d` and `a\to c,c\to e,e\to d`, the interval `[a,d]` has a two-link path `a\to b\to d` and a three-link path `a\to c\to e\to d`. Hence `d_c(a,d)=2` while `T_{\rm op}(a,d)=3`. Adding the shortcut `a\to d` changes `d_c` to `1` and leaves `T_{\rm op}=3`. Exact lab: `non_graded_min_max` `[E]`. ∎

**Consequence.** "Communication distance responds to a structure" is ambiguous among: reachability (transitive closure), minimum path cost (elementary link set), and maximum distinguishable duration (chain length). They are exact invariants of different declared data and can respond with opposite signs or one can be unchanged while another changes.

---

### Proposition J2 (order-geometry response: monotone height/width, non-monotone order dimension)

Let `P=(X,<)` be a finite poset and `P^+` a relation extension on the same `X`.

1. **Monotone invariants.** `h(P^+)\ge h(P)`, `w(P^+)\le w(P)`, and the comparability set satisfies `{\rm comp}(P)\subseteq{\rm comp}(P^+)`. *Proof:* a chain in `P` remains a chain; an antichain in `P^+` is an antichain in `P`; comparabilities only accumulate. ∎
2. **Order dimension is not monotone.** Let `X=\{a_0,a_1,a_2,b_0,b_1,b_2\}` (6 events).
   - `A_6` (antichain): `\dim_{OM}(A_6)=2` (two reverse linear orders realize the antichain; it is not a chain). Height 1, width 6, comparability `0/15`.
   - Add the six cross-relations `a_i<b_j` for `i\ne j`: the standard example `S_3`. Every realizer needs at least three linear extensions: for each `i`, some extension must put `b_i<a_i` (else `a_i,b_i` comparable); no single extension can put both `b_i<a_i` and `b_j<a_j` for `i\ne j`, since `a_i<b_j` and `a_j<b_i` would give the cycle `b_i<a_i<b_j<a_j<b_i`. The W7-B construction `L_i=(a_j:j\ne i),\,b_i,\,a_i,\,(b_j:j\ne i)` gives three linear extensions whose intersection is exactly `S_3`, so `\dim_{OM}(S_3)=3` `[H]`; the lab independently enumerates all `48` linear extensions, verifies that no pair has intersection `S_3`, and verifies the three-order realizer `[E]`. Height 2, width 3, comparability `6/15`.
   - Add the three diagonal relations `a_i<b_i`: the complete height-2 poset `C_3`. Two linear orders `(a_0,a_1,a_2,b_0,b_1,b_2)` and `(a_2,a_1,a_0,b_2,b_1,b_0)` intersect to exactly all nine `a_i<b_j`, so `\dim_{OM}(C_3)=2` (not 1 since not total) `[H]`; lab enumerates `36` extensions and verifies the pair `[E]`.
   Thus under relation addition `A_6\subset S_3\subset C_3` the dimension sequence is `2\to3\to2`: adding comparabilities can **raise or lower** order dimension. The height/width/comparability fraction move monotonically (`1\to2\to2`, `6\to3\to3`, `0\to6\to9` out of 15).
3. **Event addition can change order dimension.** Chain `C_3` has `\dim=1`; adding an isolated event gives `4` linear extensions and `\dim=2` (explicit orders `(a,b,c,d)` and `(d,a,b,c)` realize chain plus incomparable `d`). Exact lab: `chain3_plus_isolated` `[E]`.
4. **Same Hasse carrier, different order geometry.** The chain `C_4` and the fence `F_4` (`0<1`, `2<1`, `2<3`) both have the same undirected cover graph `P_4` (`0-1-2-3`, diameter 3, degree sequence `[2,2,1,1]`), but:
   - chain: `\dim=1`, height 4, width 1, comparability `6/6`;
   - fence: `\dim=2` (5 linear extensions; the pair `(0,2,1,3)` and `(2,3,0,1)` intersects to exactly `0<1,2<1,2<3`), height 2, width 2, comparability `3/6`.
   Lab: `order_geometry.chain4_fence4_same_hasse_carrier_P4=true`, dimensions `[1,2]`, comparabilities `[6,3]` `[E]`. The graph carrier metric is identical; causal accessibility/order geometry differs.
5. **Diameter does not determine order dimension.** `C_3` has Hasse graph `K_{3,3}` (diameter 2) and `\dim=2`; `S_3` has Hasse graph `K_{3,3}` minus a perfect matching (a 6-cycle, diameter 3) and `\dim=3`; an `n`-event chain has order dimension 1 and Hasse diameter `n-1`. ∎

**Consequence.** If "geometry response" means order geometry, a single local structural change (adding a persistent causal relation or event) does not have a fixed response sign or monotone magnitude: order dimension can rise, fall or stay. Height and width do have monotone signs, but they do not capture the full order structure.

---

### Proposition J3 (external/internal horizon invisibility; state repair vs history geometry)

Let `\mathcal O_{\mathrm{int}}(o,R)` be the labelled rooted causal view (or radius-`R` causal cone) at `o`. Then:

1. **Outside-cone invisibility lemma.** If an intervention `s` changes only persistent structures supported at events/vertices outside the radius-`R` causal cone of `o`, and creates no causal path of length `\le R` to or from `o`, then `\mathcal O_{\mathrm{int}}(o,R)` is unchanged. *Proof:* by induction on depth `R` for the rooted graph view (or on the causal DAG depth), every recursive step reads only labels and edges within the depth-`R` cone; the changed structures are never visited. Hence for every inference map `I`, `\hat\Gamma_{\mathrm{int}}` is also unchanged while `\Gamma_{\mathrm{ext}}` may differ arbitrarily. ∎
2. **Exact witness `[E]`.** On `P_8` (`0-1-\cdots-7`) with observer `o=0` and `R=2`, add the far chord `(4,7)` (both endpoints have baseline distance `\ge4` from `0`). Baseline: `B_2(0)=\{0,1,2\}`, external `d(0,7)=7`, diameter 7. After: `B_2(0)` is still `\{0,1,2\}`, the depth-2 anonymous rooted view hash is unchanged (`a1fd2ff3…`), but external `d(0,7)=5` and diameter 6. Adding instead the in-cone chord `(0,2)` changes the root degree/view (hash `1301ea4c…`) and is visible. Exact lab: `external_internal` `[E]`.
3. **Repair restores state, not event-history geometry.** Let the pristine history be one persistent event `e_0` with final state `{block:1}`; let the damaged-and-repaired history be the three-event causal chain `e_0<d_1<r_2` with state trace `1 \to damaged \to 1`. Final states are equal and a state-only observer has identical observation, but the full event posets have `|X|=1` vs `3`, height `1` vs `3`, comparability pairs `0` vs `3`, and are non-isomorphic. Exact lab: `history_repair` `[E]`. This is a concrete instance of the general fact that repair/replacement adds events to the causal history even when it restores a state quotient.
4. **Graph repair restores all graph invariants by reconstruction.** In the carrier table, deleting the chosen `v^*` and then re-adding a fresh vertex with the original incident links restores the exact edge set, base distance and diameter in all nine carriers (`all_repairs_restore_baseline=true`, `[E]`). This is state-level repair; it does not preserve event identity across the damage/repair history (part 3). ∎

**Consequence.** There is no fact of the matter whether "the geometry was restored by repair" until one declares whether geometry is a functional of the current-state quotient (where repair can restore it) or of the full event order/history (where replacement changes it). An internal observer's inferred geometry is a function of its causal access, not of external geometry.

---

### Proposition J4 (fixed, adapting and inferred geometry are pairwise non-determining)

Exact finite witnesses `[E]`:

1. **Fixed carrier, changing activity.** On the triangle `G=K_3` with unweighted edges `(0,1),(1,2),(0,2)`, unweighted geometry is identical in two activity states: adjacency same, unweighted diameter 1, unweighted `d(0,2)=1`. Assign edge costs `(0,1)=(1,2)=1` and change the direct link cost `(0,2)` from `10` to `1`. Weighted operational cost `d(0,2)` changes `2\to1` while the unweighted carrier geometry is unchanged. Exact lab: `fixed_carrier_activity` `[E]`.
2. **Adapting carrier.** On `P_6` (N=6, diameter 5, `d(0,5)=5`), add a two-port relay vertex `w` adjacent to `0` and `5`: N becomes 7, diameter 3, `d(0,5)=2`. Exact lab: `adapting_carrier` `[E]`.
3. **Inferred geometry vs external geometry.** The `P_8` far-chord witness of Proposition J3 gives identical internal observation and inferred geometry with external `d(0,7)` and diameter different (`7` vs `5`, `7` vs `6`) `[E]`. By contrast, the in-cone chord is visible. Thus an inferred geometry `I(\mathcal O_{\mathrm{int}})` is a function of the observation, not of the external realization; outside-cone adapting histories fall in the same inferred-equivalence class.
4. **Carrier graph vs order geometry.** Chain4 and fence4 share the Hasse carrier `P_4` and all graph-metric invariants, yet have order dimensions `1` vs `2` and comparability `6` vs `3` (Proposition J2.4). Carrier geometry does not determine order geometry.
5. **Causal order vs operational cost.** On `\{a,b,c\}` with or without the redundant elementary link `a\to c`, the causal order is identical, but `d_c(a,c)=2` vs `1` (Proposition J1.2). Causal accessibility does not determine operational cost.

**Consequence.** None of `\Gamma_{\mathrm{ext}}` (carrier graph metric), `\Gamma_{\mathrm{ord}}` (causal order geometry), `d_c/T_{\rm op}` (operational cost/duration), and `\hat\Gamma_{\mathrm{int}}` (inferred geometry) is a function of any other. A statement about "geometric response" must name which one, for which observer, under which link/cost/coarse-graining model.

---

### Proposition J5 (no universal deletion/relay response; matched `(N,\Delta)` and low-diameter contrasts)

#### J5.1 Exact family responses

Let `n\ge4`, `P_n` the path on `n` vertices, `C_n` the cycle, `K_n` the complete graph, and `S_n` the star with center 0. Use unit links and the diametral pair noted; `\infty` denotes disconnection. The following are exact for all `n\ge4` (proved by checking the two arcs/neighbour sets; finite lab checks `n=4,5,6,7,8,9,10,12,16` `[E]`):

| carrier | diametral pair `(s,t)`, base `d` | delete one vertex | `d` after deletion | 2-port relay at `s,t`: `d` after |
|---|---|---|---|---:|
| `P_n` | endpoints, `n-1` | any internal vertex | `\infty` | `2` |
| `C_n` | `0,\lfloor n/2\rfloor`, `\lfloor n/2\rfloor` | vertex `1` on a shortest arc | `\lfloor n/2\rfloor+(n\bmod 2)` | `2` |
| `K_n` | any pair, `1` | any spare vertex | `1` | `1` |
| `S_n` | leaves `1,2`, `2` | center `0` | `\infty` | `2` |

- For `C_n`, deleting any single vertex leaves a path on `n-1` vertices, so its **diameter** is `n-2` (response `\lceil n/2\rceil-2`), even though the diametral pair distance changes by only `0` (even `n`) or `1` (odd `n`). Distance response and diameter response differ. For `P_n`, deletion disconnects both `s,t` and the graph (`\infty` diameter).
- For `K_n`, adding a two-port relay `w` adjacent to `s,t` leaves `d(s,t)=1` but increases the **diameter** from `1` to `2` (the new vertex is at distance 2 from other old vertices). For `S_n`, the same relay leaves `d(s,t)=2` and increases diameter `2\to3`. For `K_8,8` in the lab (N=16, `\Delta=8`), the relay changes `d` `2\to2` and diameter `2\to3`; for `K_{16}`, diameter `1\to2` and `d` `1\to1` (`[E]`).
- For `K_n` and `S_n`, `N=n` and maximum degree `\Delta=n-1` are identical, and both have diameter `\le2`, yet single-vertex deletion response in `d(s,t)` is `0` (stays `1`) for `K_n` and `\infty` (disconnection) for `S_n` (choosing the center). Exact lab: `K16_vs_star16_same_N_Delta=true`, `K16_relay_worsens_diameter=true` `[E]`.
- For `P_n` and `C_n`, `N=n` and `\Delta=2` are identical, yet deletion response is `\infty` for `P_n` and finite (`0` or `1` in `d`, linear in diameter) for `C_n`. Same `(N,\Delta)`, different response class.
- In the N=16 table, `heap_tree16` has `\Delta=3`, diameter 7 and deleting the root (on the diametral path) disconnects; `P16` (`\Delta=2`) deletion disconnects; `C16` (`\Delta=2`) deletion keeps `d(0,8)=8` and raises diameter `8\to14`; `torus4x4` and `Q4` (`\Delta=4`, diameter 4) have zero response to the chosen single deletion and relay reduces `d=4\to2`; `circ16(1,4)` (`\Delta=4`, diameter 3) deletion leaves `d` and diameter unchanged and relay reduces `d=3\to2`; `star16`, `K16`, `K8,8` have no vertices outside radius 2 from the chosen `s`.

#### J5.2 Adding a structure is not monotone improvement

For a fixed vertex set, adding edges cannot increase any shortest-path distance or the diameter (standard monotonicity of shortest paths). **Adding vertices/edges is different:** the `K_{16}` relay above leaves old distances unchanged but increases diameter `1\to2`; a pendant path attached to a clique likewise increases diameter without shortening any old pair distance. Thus "more persistent structure" has no universal sign of geometric improvement; it depends on whether the structure is a shortcut, a relay on existing routes, or a pendant/obstruction, and on which pair/diameter is queried.

#### J5.3 Low diameter does not imply low dimension: an exact reversal

Using the all-scales doubling convention of §1.3:

- **Path `P_n` has bounded doubling `\lambda(P_n)\le3`.** Proof: distances are integers. For `r<1/2`, `B(v,2r)=\{v\}`, covered by one radius-`r` ball. For `r\ge1/2`, let `q=\lfloor r\rfloor\ge0`; `B(v,2r)=[v-m,v+m]` in path coordinates with `m=\lfloor2r\rfloor\le2q+1`. The three radius-`r` balls centred at the vertices `v-q-1`, `v`, `v+q+1` (clamped at path endpoints, where fewer suffice) cover `[v-2q-1,v+2q+1]\supseteq B(v,2r)`, because each ball of integer radius `q` covers an interval of length `2q+1`. Hence `\lambda\le3`. ∎
- **Complete graph `K_n` has `\lambda(K_n)=n`.** At `r=1/2`, `B(v,1)=V` (every distinct pair has distance 1); every closed radius-`1/2` ball is a singleton (distinct vertices are at distance `1>1/2`), so covering `B(v,1)` requires all `n` points. ∎
- **Star `S_n` has `\lambda(S_n)=n` at `r=1/2`** for the same reason at the center (`B(0,1)=V`, all radius-`1/2` balls singletons). ∎

Therefore `K_n` has diameter `1` and doubling constant `n`, while `P_n` has diameter `n-1` and doubling constant `\le3`: **low diameter does not imply low doubling dimension, and in this pair the orders are reversed.** The finite lab records both scales (`K6`: half-scale cover 6, integer-scale cover 1; `P6`: 3 vs 2; `[E]`) to show why integer-scale-only proxies can hide the effect. This reinforces W3-T5's examples (`star K_{1,n-1}` `\dim_{\rm dbl}=\Theta(\log n)`, expander families, trees; `[I]`) and the LLR theorem that constant-degree expanders have Euclidean `\ell_p` distortion `\Omega(\log n)` in every dimension (Theorem 3.2(6), `[P]`). Low diameter is a statement about how quickly all pairs are reached; it is not a spatial-dimension or geometric-response measurement.

#### J5.4 Presentation/scale non-invariance

Replacing every edge by a path of `k` unit edges scales all finite link-path distances by `k` (`P_6`: endpoint distance `5,10,15` for `k=1,2,3`, `[E]`). Hence a response magnitude `\Delta_d` is not invariant under subdivision, while reachability/order on named events is. A "response per unit" or "curvature-like" normalization needs a declared refinement/gauge axiom; without it, numerical response values are representation-relative (cf. W7-B presentation relativity `[I]`).

---

### Proposition J6 (what would be needed for a universal response/curvature statement)

The exact counterexamples above rule out any universal response law derived only from coarse carrier data (`N`, `\Delta`, `D`, connectivity) or from causal order alone:

1. **Coarse parameters do not determine response.** Proposition J5.1 gives equal `(N,\Delta)` with deletion response `0` vs `\infty` (`K_n` vs `S_n`), and equal `(N,\Delta=2)` with `\infty` vs finite (`P_n` vs `C_n`); Proposition J2 gives identical Hasse graph metric with different order dimension response (`C_4` vs `F_4`).
2. **Causal order alone does not determine operational distance or scale.** Proposition J1 gives same order with different cost, and subdivision-invariance fails.
3. **Internal observations do not determine external geometry.** Proposition J3 gives identical rooted view with different external distances/diameters.

To obtain a nontrivial universal *response* statement across carriers—and a fortiori a curvature statement—at least the following additional axioms must be supplied (they are not consequences of the declared finite models):

- **A1 — Declared operational link/cost semantics.** Fix the elementary interaction relation, direction/symmetry, edge weights, and whether distance is minimum path cost, maximum distinguishable chain duration, or an information-flow/min-cut capacity. Without A1, "distance response" is ambiguous (J1; D4 conditions C2/C3 `[I]`).
- **A2 — Structure-to-carrier coupling map.** Specify how persistent structures/activity map to the effective source/field (`T`-like object) and how that source modifies the same carrier links/costs (a local coupling law and coupling strength). Without A2, adding a structure outside a cone is invisible (J3) and different structure types can have different responses; a GR-like statement needs a *universal* coupling of all forms of persistent organization to one geometric field.
- **A3 — Scale/conformal calibration.** Causal order alone fixes at most a conformal class (HKMM theorem, Surya Theorem 2.1 `[P]`; D1/D3 `[I]`). A volume/number measure, proper-time/length standard, or faithful-embedding density `\rho_c` (Surya Sect. 3, Eq. (7) `[P]`) is needed to fix scale; subdivision scaling (J5.4) shows response magnitudes are otherwise presentation-dependent.
- **A4 — Representation and coarse-graining equivalence.** Declare whether geometry is defined on the current-state quotient or the full event history (J3.3), and whether edge subdivision/refinement is a gauge equivalence (J1.3, J5.4). Repair restores state but not history; without A4 "geometry restored" is under-specified.
- **A5 — Regularity class.** Specify a class such as manifoldlike causal order, bounded-degree/bounded-density with a growth or doubling bound, or statistical homogeneity/isotropy. Diameter alone admits both `K_n` (D=1, `\lambda=n`) and `P_n` (D=n-1, `\lambda\le3`), and low-diameter expanders violate low-dimensional metric geometry (J5.3; LLR `[P]`; W3-T5 `[I]`). No physical dimension or curvature can be read from low diameter or arbitrary graph connectivity.
- **A6 — Dynamics/field equation and conservation.** A prediction of response requires a dynamical law (e.g. a variational action or field equation) plus conservation/initial-boundary data. Quantum graphity *postulates* a Hamiltonian on graph edges and argues a low-energy ordered phase emerges as a phase of that specific dynamics (Konopka–Markopoulou–Severini, abstract and Sects. I–II `[P]`); the Benincasa–Dowker causal-set action is *proposed* and its mean approximates `\Box-\frac12 R` only under a faithful sprinkling approximation, a nonlocality scale `l_k`, slow fields, curvature radius `r\gg l_k`, and fluctuation suppression (Benincasa–Dowker Eqs. (2)–(14), especially Eq. (12) and surrounding text `[P]`); causal-set sequential growth models *assume* causality and discrete general covariance to derive stochastic dynamics (Rideout–Sorkin abstract `[A]`). None of these is derived from response kinematics.
- **A7 — Universality across structure types and observers.** One must establish that different persistent structures (memory blocks, repair modules, communication relays, clocks) source the same geometric field with one coupling, and fix the observer/access map (external vs internal; rooted view vs detector record). Internal geometry is observer-relative (Knuth–Bahreyni observer chains and chain-projection coordinates depend on the chosen chain and do not quantify all poset elements, Sects. II–IV `[P]`; LeMaitre–Perche reconstruct metric components in external analysis from an RL agent's memory, with the spacetime supplied and conformal freedom fixed by a convention, abstract and Sect. I `[P]`; W7-B fiber/kernel theorem `[I]`).

**Curvature disclaimer and exact alternatives.** Even when one defines a purely graph-theoretic "curvature-like response" (for example the change `d_{G-v}(s,t)-d_G(s,t)`, the most vital node functional of Nardelli–Proietti–Widmayer, `[P]`, or `\Delta` diameter under a structure change), it is **not** physical curvature:
- The most-vital-node functional is a shortest-path replacement problem in a supplied metric graph; it depends on the chosen terminals, metric, and edge weights (Nardelli et al., abstract and Sect. 2 `[P]`).
- Ollivier's coarse Ricci curvature `\kappa(x,y)=1-\mathcal T_1(m_x,m_y)/d(x,y)` requires a chosen metric `d` and random-walk kernel `m_x`; it recovers Riemannian Ricci curvature only in a small-step manifold limit and gives `\kappa=0` on `\mathbb Z^N`, `1/N` on the discrete cube, and negative values on non-elementary hyperbolic groups (Definition 3; Proposition 6; Examples 4, 8, 15 `[P]`). It is a Riemannian/metric-measure contraction notion, not Lorentzian curvature, and has no causal order in its definition.
- Benincasa–Dowker's causal-set scalar-curvature estimator is a nonlocal order-interval sum; on a generic poset it is just an alternating count of interval sizes, and its interpretation as `R` requires the continuum-approximation/scale-hierarchy hypotheses above (`[P]`, Eqs. (8)–(14)).
- Forman's combinatorial Ricci curvature is another cell-complex/Bochner analogue `[R]` (bibliographic record only this pass), showing even within discrete geometry that "curvature" is a family of distinct definitions, not one graph-connectivity invariant.
- No Lorentzian signature, metric scale, Einstein equation, or quantum-gravity conclusion is drawn here. The conformal-gauge freedom and causal-degeneracy counterexamples of D1/D3 `[I]` already show causal order cannot fix scalar curvature; the present finite results show that even a declared metric response is carrier- and presentation-dependent absent A1–A7.

---

## 3. Finite lab evidence (`[E]`)

Directory: `experiments/computation_as_spacetime/wave8/W8_J_dynamical_geometry/`.
Producer `w8j_lab.py` writes `results.json` deterministically (`25/25` checks true; `results.json` SHA-256 `aa7826674120a28d85a88ea199c8b0a383119f8821a62a9fbc7733e17b74695f`); independent `tests/test_w8j_lab.py` does not import the producer, rebuilds graphs/views/posets/linear-extension certificates, and runs `11` unittest checks; two producer runs under `PYTHONHASHSEED=1,2` are byte-identical; no `random`/`time`/`datetime` imports.

### 3.1 Matched-`N=16` carrier response table (`null` = `\infty`/disconnected)

| carrier | `\Delta` | `D` | diam. pair / base `d` | `v^*` | `d` after delete | `D` after delete | `d` after relay | `D` after relay | ball profile `|B_r(s)|`, `r=0..4` | half-scale cover |
|---|---:|---:|---|---:|---:|---:|---:|---:|---|---:|
| `P16` | 2 | 15 | `(0,15)` / 15 | 1 | `null` | `null` | 2 | 8 | `[1,2,3,4,5]` | 3 |
| `C16` | 2 | 8 | `(0,8)` / 8 | 1 | 8 | 14 | 2 | 8 | `[1,3,5,7,9]` | 3 |
| `torus4x4` | 4 | 4 | `(0,10)` / 4 | 1 | 4 | 4 | 2 | 4 | `[1,5,11,15,16]` | 5 |
| `Q4` | 4 | 4 | `(0,15)` / 4 | 1 | 4 | 4 | 2 | 4 | `[1,5,11,15,16]` | 5 |
| `heap_tree16` | 3 | 7 | `(11,15)` / 7 | 0 | `null` | `null` | 2 | 6 | `[1,2,4,6,9]` | 4 |
| `star16` | 15 | 2 | `(1,2)` / 2 | 0 | `null` | `null` | 2 | 3 | `[1,2,16]` | 16 |
| `K16` | 15 | 1 | `(0,1)` / 1 | 2 | 1 | 1 | 1 | 2 | `[1,16]` | 16 |
| `K8,8` | 8 | 2 | `(0,1)` / 2 | 8 | 2 | 2 | 2 | 3 | `[1,9,16]` | 9 |
| `circ16(1,4)` | 4 | 3 | `(0,6)` / 3 | 1 | 3 | 3 | 2 | 3 | `[1,5,12,16]` | 5 |

The table is exact for these nine finite carriers; asymptotic claims are only those proved analytically in Proposition J5. The panel deliberately mixes geometric/low-growth carriers (`P16`, `C16`, `torus4x4`, the 4-cube `Q4`, and the bounded-degree `heap_tree16`) with low-diameter non-geometric carriers (`star16`, `K16`, `K8,8`, and the 4-regular low-diameter circulant `circ16(1,4)`). `Q4` and `torus4x4` happen to share diameter, ball profile and these response values at this size; the family-level claims do not identify the two. The `half-scale cover` column is `\max_v|B(v,1)|=\Delta+1` at `r=1/2`.

### 3.2 Order-geometry table

| poset (6 events unless noted) | `\dim_{OM}` | linear extensions | height | width | comparability |
|---|---:|---:|---:|---:|---|
| `A_6` antichain | 2 | 720 | 1 | 6 | 0/15 |
| `S_3` standard example | 3 | 48 | 2 | 3 | 6/15 |
| `C_3` complete height-2 | 2 | 36 | 2 | 3 | 9/15 |
| `C_4` chain (4) | 1 | 1 | 4 | 1 | 6/6 |
| `F_4` fence (4) | 2 | 5 | 2 | 2 | 3/6 |
| `C_3` chain (3) | 1 | 1 | 3 | 1 | 3/3 |
| chain3 + isolated (4) | 2 | 4 | 3 | 2 | 3/6 |

`S_3` has no two-extension realizer (exhaustive pair check), and the explicit 3-extension realizer is verified; `C_3` has the explicit 2-extension realizer; `F_4` has an exact 2-extension realizer. `C_4` and `F_4` have the same undirected Hasse graph `P_4`; their graph diameters are both 3.

### 3.3 Selected exact outputs

- **Accessibility/cost/duration:** redundant link: reachability equal, `d_c: 2\to1`, `T_{\rm op}:2\to2`; non-graded interval: `d_c=2, T_{\rm op}=3`, shortcut `d_c:2\to1, T_{\rm op}=3`; subdivision `d_c:1\to2` with named order isomorphic; reachability monotone inclusion under added/deleted links (`base_size=6, added_size=6, deleted_size=2`).
- **External/internal:** P8 far chord `(4,7)`: view hash unchanged, `B_2(0)=\{0,1,2\}` unchanged, external `d(0,7):7\to5`, diameter `7\to6`; in-cone chord `(0,2)`: view hash changes.
- **Fixed/adapting/inferred:** triangle weighted `d(0,2):2\to1` with fixed unweighted geometry; P6 relay `d(0,5):5\to2`, N `6\to7`, diameter `5\to3`; P8 inferred witness as above; chain4/fence4 same Hasse carrier.
- **Repair/history:** final state equal; history event counts `[1,3]`, heights `[1,3]`, comparables `[0,3]`, non-isomorphic; all 9 carrier repairs restore baseline edges/distance/diameter.
- **Doubling small carriers:** `K6` half-scale 6 / integer-scale 1; `P6` 3 / 2; `C6` 3 / 2; `star6` 6 / 1; `Q3` 4 / 2; `torus2x4` 4 / 2. (`integer-scale` = exact cover of `B(v,2)` by radius-1 balls; the half-scale value is the exact singleton cover at `r=1/2`.)
- **Subdivision:** P6 endpoint distances `5,10,15` for `k=1,2,3`; N `6,11,16`.

**What the lab does not show.** No claim about infinite families beyond the elementary proofs; no exhaustive classification of all graphs or posets; no dynamic/causal-set sprinkling simulation; no learning/inference experiment; no physical geometry. The nine N=16 carriers are a finite comparison panel, not a census.

---

## 4. What fails, what is refuted, and limits

1. **Refuted tempting claim: "same `(N,\Delta,D)` or low diameter determines response."** `K_{16}` and `star16` have identical N=16, `\Delta=15`, both diameter `\le2`, yet single-vertex deletion leaves `d=1` in `K_{16}` and disconnects `s,t` in `star16`; `P16` and `C16` both have `\Delta=2` and N=16, yet deletion disconnects in `P16` and gives finite distance/diameter change in `C16`. Exact `[H]`/`[E]`.
2. **Refuted tempting claim: "adding a persistent structure cannot worsen geometry."** Adding a two-port relay to `K_{16}` raises diameter `1\to2` while leaving `d(0,1)=1`; in `star16` diameter rises `2\to3`. Edge addition on a fixed vertex set is monotone, but vertex/edge structure addition is not. Exact `[E]`.
3. **Refuted tempting claim: "order geometry responds monotonically to added causal structure."** Height and width do, but order dimension does not: `A_6\to S_3\to C_3` gives `\dim_{OM}=2\to3\to2`. Exact `[H]`/`[E]`.
4. **Refuted tempting claim: "the same local activity determines internal geometry."** The P8 far-chord intervention changes external distances/diameter while the radius-2 rooted view and ball are identical; internal detection requires causal contact with the intervention. Exact `[H]`/`[E]`.
5. **Refuted tempting claim: "repair restores geometry."** It restores current-state graph distances/diameters in our carriers, but the event-history poset is changed (more events, different height/comparabilities); the answer depends on the declared coarse-graining. Exact `[H]`/`[E]`.
6. **Refuted tempting claim: "low diameter = low dimension."** Exact reversal: `K_n` has `D=1` and `\lambda=n`; `P_n` has `D=n-1` and `\lambda\le3`; `S_n` has `D=2` and `\lambda=n`. Exact `[H]`/`[E]`; W3-T5 `[I]`; LLR expander distortion `[P]`.
7. **Refuted tempting claim: "graph connectivity change is physical curvature."** Graph-metric response is carrier/terminal/kernel/scale dependent (most vital node `[P]`; Ollivier curvature kernel/metric dependent `[P]`; BD estimator requires sprinkling, scale hierarchy, slow fields `[P]`); no Lorentzian signature/scale/Einstein dynamics is supplied. Not established and explicitly disclaimed.
8. **Scope and residual risks.** (i) All exact finite computations are on N=16 carriers and 6-event posets; asymptotic claims are limited to the elementary `P_n,C_n,K_n,S_n` families and the path/complete doubling argument. (ii) `S_3`/`C_3` lower/upper proofs are elementary and lab-checked; general `S_n` is inherited from W7-B `[I]`. (iii) The internal observer is a canonical rooted view or causal cone, not a learning agent; `I` is any declared inference map and no optimality of inference is claimed. (iv) The expander/LLR statement is used only as a known distortion bound (`[P]`), not reproved; no expansion or separator computation is added here. (v) The "history vs state" model is an abstract trace, not a full local-rule repair implementation; it complements, but does not replace, the W6-C/W7-K fault-repair constructions. (vi) No claim about dynamic causal sets, generativity, agency, biology, quantum gravity or physical curvature is made. (vii) `[R]` Forman is bibliographic only; `[A]` Rideout–Sorkin and Bombelli–Henson–Sorkin are abstract-only this pass; all other primary claims were read in the HTML/PDF text with section/definition/equation locators stated.

---

## 5. External primary-source ledger (this pass)

1. `[P]` S. Surya, "The causal set approach to quantum gravity," *Living Reviews in Relativity* **22**, 5 (2019), arXiv:1903.11544v2, DOI 10.1007/s41114-019-0023-1. Read arXiv HTML: abstract; Sect. 2 HKMM theorem statement (**Theorem 2.1**, chronological bijection between future/past-distinguishing spacetimes `\Rightarrow` conformal isometry for `d>2`); Sect. 3 causal set as locally finite poset and **Eq. (7)** faithful embedding at density `\rho_c`, uniform with respect to spacetime volume; Sect. 3.1 Hauptvermutung stated as conjecture; discussion of Kleitman–Rothschild posets. (Page numbers not available in HTML; section/theorem/equation labels recorded. D1/D3 `[I]` supply PDF page locators.)
2. `[P]` T. Konopka, F. Markopoulou, S. Severini, "Quantum Graphity: a model of emergent locality," *Phys. Rev. D* **77**, 104029 (2008), arXiv:0801.0861v2. Read arXiv HTML abstract and Sects. I–II: states are graphs on `N` vertices (edge occupation on `K_N`); Hamiltonian valence and closed-path terms with coupling constants; high-energy permutation-invariant phase vs proposed low-energy ordered/low-dimensional/local phase; the authors state it is "not a quantization of the Einstein equations" and that geometry is identified in the low-energy phase from network properties. Used as prior art for a postulated dynamical graph geometry, not as a derivation from generic response.
3. `[P]` D. M. T. Benincasa, F. Dowker, "The Scalar Curvature of a Causal Set," *Phys. Rev. Lett.* **104**, 181301 (2010), arXiv:1001.2725v4. Read arXiv HTML: abstract; causal set definition (locally finite poset, order interval, link); **Eqs. (2)–(3)** discrete d'Alembertian layers; **Eqs. (8)–(9)** smeared operator `B_k` with nonlocality scale `l_k`; **Eq. (12)** `\lim_{l_k\to0}\bar B_k^{(i)}\phi=(\Box-\frac12 R)\phi`; surrounding text: requires causal set well approximated by curved spacetime, field slowly varying on `l_k`, curvature radius `r\gg l_k`, and fluctuation damping/expectation; Eq. (14) alternating sum of interval counts.
4. `[P]` Y. Ollivier, "Ricci curvature of Markov chains on metric spaces," *J. Funct. Anal.* **256**(3):810–864 (2009), arXiv:math/0701886v4. Read arXiv HTML: **Definition 1** random walk on metric space, **Definition 2** `L^1` transportation distance, **Definition 3** `\kappa(x,y)=1-\mathcal T_1(m_x,m_y)/d(x,y)`; **Proposition 6** and Example 7 small-ball Riemannian limit; **Example 4** `\mathbb Z^N` curvature 0; **Example 8** lazy random walk on discrete cube has `\kappa=1/N`; **Example 15** non-elementary `\delta`-hyperbolic groups negative curvature. Used for the metric/kernel dependence of graph curvature.
5. `[P]` G. W. Knuth, N. Bahreyni, "A potential foundation for emergent space-time," *J. Math. Phys.* **55**, 112501 (2014), arXiv:1209.0881v3. Read arXiv HTML: abstract; Sect. II events/poset/observer chain; Sect. III monotone valuation and interval length; Sect. IV chain projection `(Px,\overline P x)`; text notes chain-based coordinates depend on the chosen chain and that not all poset elements can be quantified. Later coordinated-chain/Minkowski derivation (Sects. V–VI) not read in full this pass; no quantitative use is made of it.
6. `[P]` P. A. LeMaitre, T. R. Perche, "Spacetime Emergence in the Memory of a Learning Agent," arXiv:2611.03596v1 (2026). Read arXiv HTML abstract and Sect. I: RL agent in supplied (3+1)-dimensional Minkowski spacetime with UDW detectors; no metric or causal structure supplied to the agent; planner memory learns null structure; external analysis reconstructs metric components (`g_{tt}\simeq-0.99988`, `g_{tx}\simeq7.79\times10^{-8}`, with conformal freedom fixed by `g_{xx}=1`); text stresses geometry is inferred from operational records. Used as prior art for inferred/external distinction; no claim that internal representation is an intrinsic geometry.
7. `[P]` E. Nardelli, G. Proietti, P. Widmayer, "Finding the most vital node of a shortest path," *Theoret. Comput. Sci.* **296**(1):255–268 (2003), DOI 10.1016/S0304-3975(02)00438-3. Read PDF: abstract; Sect. 2 definitions of `G-v`, replacement path `d_{G-v}(r,s)`, most vital node; **Theorem 1** `O(m+n\log n)` algorithm for 2-node-connected positively weighted undirected graphs. Prior art for the deletion-distance response functional; their problem is algorithmic, not geometric-response/curvature.
8. `[P]` N. Linial, E. London, Y. Rabinovich, "The geometry of graphs and some of its algorithmic applications," *Combinatorica* **15**(2):215–245 (1995) (preliminary FOCS 1994). Read PDF: abstract; Definition 2.1 metric dimension with distortion; **Theorem 3.2(6)**: every embedding of an `n`-vertex constant-degree expander into any `\ell_p` space, `2\le p\le\infty`, of any dimension has distortion `\Omega(\log n)`. Used only for the non-geometric low-diameter contrast.
9. `[A]` D. P. Rideout, R. D. Sorkin, "A Classical Sequential Growth Dynamics for Causal Sets," *Phys. Rev. D* **61**, 024002 (2000), arXiv:gr-qc/9904062. Abstract read: starts from causality conditions and a discrete form of general covariance to derive stochastic sequential growth; used as prior art that causal-set dynamics is postulated/derived from covariance axioms, not from generic graph response.
10. `[A]` L. Bombelli, J. Henson, R. D. Sorkin, "Discreteness without symmetry breaking: a theorem," *Mod. Phys. Lett. A* **24**, 2579–2587 (2009), arXiv:gr-qc/0605006. Abstract read: no equivariant measurable map from Poisson sprinklings to spacetime directions (even locally); no finite-valency graph associated to a sprinkling consistently with Lorentz invariance. Supports no-finite-valency/Lorentz boundary; theorem statement also inherited from D3 `[I]`.
11. `[R]` R. Forman, "Bochner's Method for Cell Complexes and Combinatorial Ricci Curvature," *Discrete Comput. Geom.* **29**(3):323–374 (2003), DOI 10.1007/s00454-002-0743-x. Bibliographic/search-record read only (not primary-read); cited only to note another combinatorial curvature definition exists.
12. `[I]` Internal `[I]` sources read this pass: `D1-order-to-metric.md` (HKMM/Malament, conformal freedom, causal sets, faithful embedding, dimension estimators; primary citations therein), `D3-curvature-horizons.md` (order cones vs light cones, curvature not connectivity, horizons, symmetry), `D4-operational-metrics.md` (operational primitives, min/max duality, order/operational agreement conditions and counterexamples), `W6-C_uniform_geometry.md` (supplied-metric qualification, `P_6` two-metric witness, low diameter not dimension, coding/repair background), `W7-B_realization_fibers_nonforcing.md` (fiber decomposition, view/cover non-forcing, order-dimension forcing, supplied-metric cost coordinate), `W7-K_cross_disciplinary_transfer.md` (asynchronous repair/observer-relative transfer; no geometry claims), `SYNTHESIS_WAVE7.md` (open list), `W2-T2_resource_forcing_geometry.md` (resource classes, non-forcing), `W3-T5_dimension_dictionary_sustained_geometry.md` (dimension dictionary; star/expander/tree independence witnesses).

---

## 6. Unresolved items and redirection

- **No universal response law** has been proved or refuted for all bounded-degree graphs; the exact refutations concern functions of coarse data (`N,\Delta,D`) and pairwise non-determination. Characterizing which carrier classes admit a common response functional is `[O]`.
- **Coupling from persistent organization to geometry** (`A2`) is absent. In particular, no operational definition of a stress-energy-like source from arbitrary persistent structures (memory, repair modules, clocks, relays) is provided; our response table shows structure-type and carrier dependence. This is the main missing bridge to any physical-lift reading.
- **Internal inference dynamics** are modeled only by declared rooted views/cones; no learning, adaptation, or optimal-inference theory is developed. The LeMaitre–Perche setup `[P]` suggests an empirical/operational route, but it reconstructs in an externally supplied spacetime; no uniqueness or necessity claim follows.
- **Order-geometry response under genuine dynamical causal-set growth** (Rideout–Sorkin `[A]`; Benincasa–Dowker `[P]`) is not simulated. Our finite poset examples show non-monotonicity but are not causal-set sprinklings.
- **Repair/history** is modeled abstractly and at graph level; a local-rule realization of repeated damage/repair that tracks both state quotient and event-history order is left as a future bridge to W6-C/W7-K.
- **Relation to Wave-8 constructional dependence** (W8-A) is not established: no claim that adding/repairing persistent organization creates a non-spectator constructional dependence; the lane deliberately keeps response kinematics separate from organized generativity.

**What would count as next progress.** (i) A theorem naming a carrier class and a structure-to-carrier coupling where a single response law holds, with matching counterexamples when any axiom is dropped; (ii) a causal-set or manifoldlike discrete model where order-geometry invariants respond to defined persistent structures and the continuum/estimator relation is controlled; (iii) an operational observer model that reconstructs its own inferred geometry and can distinguish fixed/adapting/repair histories from internal records; (iv) a formal link from response to a dynamical/action principle, stated as a physical hypothesis rather than an emergent result.

---

## 7. Files, commands, validation

**Created (only these):**
- `notes/computation_as_spacetime/wave8/W8-J_dynamical_geometry.md` (this note)
- `experiments/computation_as_spacetime/wave8/W8_J_dynamical_geometry/w8j_lab.py`
- `experiments/computation_as_spacetime/wave8/W8_J_dynamical_geometry/results.json`
- `experiments/computation_as_spacetime/wave8/W8_J_dynamical_geometry/tests/test_w8j_lab.py`
- `experiments/computation_as_spacetime/wave8/W8_J_dynamical_geometry/README.md`

**Commands (from `/home/erikg/causal-fabric`):**
```bash
PYTHONDONTWRITEBYTECODE=1 python3 experiments/computation_as_spacetime/wave8/W8_J_dynamical_geometry/w8j_lab.py
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s experiments/computation_as_spacetime/wave8/W8_J_dynamical_geometry/tests -p 'test_*.py' -v
```
Recorded: producer `checks: 25 all_pass: True`; independent suite `11` tests passed; `results.json` SHA-256 `aa7826674120a28d85a88ea199c8b0a383119f8821a62a9fbc7733e17b74695f`; rerun under `PYTHONHASHSEED=1,2` byte-identical; no prior file modified; no commit; no staged files. Scope: exact finite computations only; no physical curvature/dimension/quantum-gravity claim; no novelty claimed for most-vital-node, causal-set, curvature, observer-chain, expander, or linear-extension results.
