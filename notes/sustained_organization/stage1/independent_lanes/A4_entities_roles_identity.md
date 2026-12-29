# A4 — Entities, roles, identity (independent lane, Stage 1)

Scope: what makes an enduring object or role a *causal* pattern rather than a label; how
identity survives transformation, interaction, part replacement, repair, re-encoding, and
change of scale; and when persistence forces a bearer, an interface, or shared structure.
Labels: **proved** (derivation written here), **conjectural**, **unverified**. No
literature search was run in this lane; "prior art" entries are recalled standard machinery,
not verified citations.

Working frame: a region of spacetime is a transducer (`context.md`). Roles are therefore
defined *at boundaries*, and "identity" must be an equivalence class of boundary
behaviour, not a name for atoms.

## 1. Definitions (operational, boundary-relative)

- **Slice transducer.** For region `R` with boundary `∂R` split into past/future ports,
  `T_R` is the exact relation (or tensor) among ports with `R`'s interior forgotten.
- **Role.** A role `ρ` is an equivalence class of slice transducers under a declared group
  `G` of role-preserving re-encodings of the ports (in the calibration convention, `G` =
  arbitrary invertible local linear maps on parties, and promotion/reflection of ports).
  A role is never a single tensor; it is an orbit.
- **Bearer.** A connected region `R` together with a realization map `R ↦ ρ`.
- **Object.** `(ρ, R, t↦R(t))`: a role plus a worldtube of bearers along which the role
  class is preserved slice-to-slice.
- **Persistence (definition).** The object persists on `[t0,t1]` iff there is a chain of
  bearers `R(t)` whose induced slice transducers stay in `ρ`, and the transport between
  consecutive slices is role-preserving — i.e. lives in `G` (translation and reflection of
  the role, if those are declared free, count; hidden deformation of the role does not).
- **Identity test (operational).** Two candidate bearers are the *same* object iff no
  port-level intervention in the allowed set separates their role classes. Identity is
  thereby exactly what the boundary can cash out; anything finer is **nominal** identity
  (a token label) and is gauge-removed by `G`.
- **Minimal bearer / closure.** For a fixed role `ρ` and a set `C` of components, let
  `cl(S)` be the set of components whose state is forced up to `G` whenever `S`'s
  boundary transducer is fixed to `ρ`. `S` *bears* `ρ` iff `cl(S)` covers the role's
  depending components. Minimal bearers are the spanning sets of this closure.
  Reading this as a matroid is **conjectural** (see §5): the exchange axiom is not automatic.

## 2. Persistence under the four listed pressures

1. **Transformation (free evolution).** Under an internal rule the bearer's worldtube
   moves; identity in the sense of §1 is a *path* in the quotient `Transducers/G`, i.e. a
   lift of a class to a history. Consequence (**proved**, by definition): two distinct
   histories that stay in the same role class are the same object at role level, even
   though their worldtubes differ. Frame-relative "same place" is not part of the
   definition; only role-class plus declared `G` transport is. This matches the
   `context.md` instruction to price frames (fixed / best / worst) rather than assume one.
2. **Interaction.** After coupling to an ancilla, the joint boundary transducer changes,
   but the role survives on `[t0,t1]` if the marginal on the object's own ports returns to
   `ρ` whenever the ancilla ports are marginalized. Operational test: is `Tr_ancilla`
   of the joint transducer back in `ρ`? If yes for all ancilla probes, interaction was
   *role-invisible*; if only for some, the role is *probe-relative* and must be reported
   with its probe class.
3. **Replacement.** Component `c` is *replaceable* for `ρ` iff the transducer on
   `∂R` is unchanged (mod `G`) for every internal realization of `R\c` realizing `ρ`.
   Full replaceability of every single component is exactly the condition for surviving
   arbitrary one-at-a-time part swaps.
4. **Repair.** Repair is not replacement: it is a *sequence* of local operations mapping a
   role-degraded state back into `ρ`. Definitional separation matters — a device whose
   parts are irreplaceable may still be repairable (a closed mechanical clock), and one
   whose parts are replaceable need not be repairable (an unobserved bit written by a
   sensor and read once). Repair requires a *symptom-to-action* map on a restricted port
   set, i.e. extra observable structure that `ρ` alone does not supply.
5. **Alternative encodings.** Under `G`, all encodings in the orbit are the same role.
   Therefore "the object was re-encoded" is not an observable event at role level. Any
   claim that a re-encoding *destroyed* an object must name a port set where the orbit
   class changes — otherwise it is a claim about labels.
6. **Scale change.** Blocking `t` cells into one port (`t = 2^k`, `N = 3t`, `t` steps in
   `context.md`) is a coarse-graining map `π_t` on transducers. `π_t` is not injective on
   the orbit space: distinct `t=1` roles can collapse to one blocked role, and the blocked
   role's persistence can hold while no `t=1` role persists in the same way (and
   conversely: a blocked role can be *fabricated* by a translation orbit that returns the
   pattern to the same block phase). Hence **identity is scale-relative** (conjectural in
   general, proved for `π_t` non-injectivity by construction of two roles differing only
   in phase within a block).

## 3. When persistence necessitates structure

- **Bearer necessity (proved).** If the intervention set of `ρ` has two subsets whose
  required constraints cannot be enforced by any single connected region (i.e. every
  candidate `R` fails to control one constraint through `∂R`), then the role has no single
  bearer; its bearers are two regions plus a relation. Report as *distributed role*, not as
  a hidden object.
- **Boundary necessity (proved, with the caveat below).** Body of §1: if two regions have
  identical full-boundary transducers for all allowed interventions, no experiment in the
  allowed class distinguishes them, so a further identity claim is unfalsifiable within the
  framework. The caveat is *common cause*: an internal variable unobservable at `∂R` but
  shared by scale changes or by joint measurements lies outside the transducer and is
  outside the framework. State which boundary was used.
- **Shared structure / redundancy (proved, code form).** Under §2.3: if for *every*
  single component `c`, `R\c` still realizes `ρ` on `∂R`, then `ρ` is encoded redundantly
  across `C`. This is exactly the condition that a classical code has distance `≥ 2`;
  requiring survival of any `k` deletions is distance `≥ k+1`. So *reusable/repairable
  persistence forces shared structure*: a single-bearer object cannot be deleted-robust.
  Quantitative seam: the dependence system of §1 (spanning sets of the closure) gives the
  minimal redundancy, and its rank is the retained-state cost that the `context.md`
  causal-state baseline charges as `ceil(log2(max class count))`.
- **Boundary necessity under interaction.** Persistence under arbitrary ancilla probes
  forces the role to live on ports; an entirely internal "essence" makes persistence
  untestable, so *interaction-capable endurance requires an interface*.
- **What does not follow.** Persistence does *not* require material continuity (a
  glider in Rule 170, `y_i = x_{i+1}`, is a pure shift: any single confined pattern
  reappears one cell over each step; the role class is preserved in a way that no
  per-cell token identity is), nor a unique encoding, nor a fixed location.

## 4. Counterexamples (each blocks a tempting universal claim)

1. **Label without role.** A wire whose only invariant is a tag readout: relabeling the
   party basis (`G` in the calibration convention) moves tag to tag' at zero cost, so the
   "token" is not a role invariant. Blocks: "identity = re-identifiable internal state".
2. **Role without bearer.** Rule 170 glider (§3). Blocks: "an enduring object needs
   persistent material support."
3. **Deletion-robust role with no unique bearer.** Classical repetition of a bit across
   three components: every single-deletion leaves the role, yet no component is "the"
   bearer. Blocks: "identity requires a unique minimal bearer" (minimal bearers are not
   unique).
4. **Repairable but not replaceable.** A closed reversible mechanism with no ports: it can
   be dissembled and returned to state, but there is no `∂R` intervention making a part
   swap role-preserving. Blocks: conflating repair with replaceability.
5. **Fragile role under interaction.** A role tuned to `G` that is destroyed by an ancilla
   probe; role-invisible only for a restricted probe set. Blocks: "role-preserving under
   its own dynamics" ⇒ "robust under interaction".
6. **Scale artifact.** Under `t`-blocking a pattern whose orbit has period `t` looks
   completely static although no `t=1` object persists. Blocks: inferring microscopic
   endurance from coarse-grained constancy (a shadow of the `context.md` stopping rule
   about small-size fits).

## 5. Findings, surprises, open questions

**Findings.**
1. Identity in this framework is necessarily a quotient object (`role = orbit mod G`,
   `object = lift of a role path`); a raw tensor is never "the" object.
2. Four pressures are logically distinct and must be reported separately: free-evolution
   persistence, interaction robustness, replaceability, repairability. Repair needs
   extra port structure that the role alone lacks (§2.4) — this is a concrete, testable
   claim for the observability lane.
3. Replacement-robustness is literally a code-distance condition (§3), so "shared
   structure" is not a metaphor: the minimum redundancy is a rank of the §1 closure.
4. The operational identity test reduces to a boundary-distinguishability count, the same
   object that the causal-state quotient baseline bounds (`context.md`): identity claims
   should be priced by the number of distinguished role classes, not by a narrative.

**Surprises.**
- Repair is *not* a strengthening of replaceability; they are independent, and the
  interaction that makes an object observable is what threatens its persistence (§4.5).
- The frame/wiring language enters at the definition, not as an afterthought: declaring
  translation free in `G` makes Rule-170-type shifters identical across slices for free,
  while charging translation makes the same glider cost a wire per step. Identity and
  frame pricing are the same knob. This should be reported to the frames lane (lane 10)
  as a convention that must be stated before any "persistence" number.

**Open questions.**
1. Does the §1 closure define a matroid on realistic roles (exchange axiom), or only a
   convex geometry / antimatroid? A counterexample would itself be reportable.
2. Can `π_t` collapse be quantified? Conjecture: the number of `t=1` roles per blocked role
   is bounded by the number of block-relative translations of a `t`-periodic orbit, so
   scale-induced identity loss is a small, enumerable quantity on the ring atlas.
3. Does role survival under *all* ancilla probes collapse to survival under a single
   entangling probe (a "universal probe")? If so, interaction robustness has a finite
   certificate and a cheap baseline comparison becomes possible.
4. Is there a role whose minimal bearer count is `> 1` (no single connected region,
   §3/§4.3) but which is *not* decomposable into repeated bounded-size triples? This is
   the direct link to the first open target in `context.md`; A4 cannot decide it alone.
5. Boundary necessity is only as strong as the declared `∂R`; the necessary-and-sufficient
   boundary size for a given role is unknown and should be attacked from the
   observability/control lane, where individual versus grouped probe costs are already
   the baseline.

## 6. Candidate prior art (recalled, not verified in this lane)

- Gauge/orbit quotients and equivalence classes of transducers: standard, and identical
  in shape to predictive-state / causal-state equivalence classes (recalled,
  formal-standard). Treat as the mandatory baseline, not a novelty claim.
- Closure systems and matroids: standard. The nontrivial question here is whether role
  dependence inherits the exchange axiom (§5.1).
- Classical error-correcting code distance as the redundancy cost of surviving deletions:
  standard; borrowed here as the codification of §3 "shared structure".
- "Autopoiesis / repair closure" style traditions (recalled: Rosen-style `(M,R)` systems,
  Kauffman-style catalytic closure): listed only as *candidate* prior art for the
  repair-versus-replacement distinction; **unverified**, and not relied on anywhere above.
  Verify against a real source before any external write-up.

## 7. What this lane hands to the others

- To lane 6 (causal quotient): the identity test in §1 and the class-count cost seam.
- To lane 7 (observability): §2.4 (repair needs extra ports) and §5.3 (universal probe).
- To lane 8 (replacement under composition): §2.3 and the code-distance reading of §4.3.
- To lane 10 (frames): §5.2 — declare free/charged translation before quoting any
  persistence or identity number.
