import Mathlib.Data.Fintype.Basic
import Mathlib.Data.Finset.Card

/-!
# Autonomous Organization Dialectic — Stage 1 local-event necessity

Finite asynchronous local-event semantics for the Stage-1 autonomous
organization models, with no primitive global clock, metric, lattice, or
supplied structure-installation action.

## Model correspondence

The definitions below are the Lean counterpart of the executable local-event
core in:

* `experiments/autonomous_organization/autonomy_core.py`:
  `AutonomyEvent(name, reads, write, rule)`, `AutonomyWorld.initial`,
  `apply_event`, and `run_word`.  An event reads a declared list of sites plus
  its write site; its rule returns either a replacement value for the write
  site (`some q`) or a disabled event (`none`).  A history is a finite list
  (`word`) of events, with event count as the only cost notion; no time
  coordinate is assumed.
* `experiments/autonomous_organization/dialectic/stage1/generational_organization.py`:
  family A uses values `VAC=0`, `RAW=1`, `SCAF=2`, `ROLE=3` and one-site-write
  rules `nucleate`, `grow`, `role`, `catalyze`, and `disrupt`.  The two
  structure predicates are `SCAF` (scaffold) and `ROLE`.
* `experiments/autonomous_organization/dialectic/stage1/resource_condensation.py`:
  family B uses values `VAC=0`, `RAW=1`, `DOUBLE=2`, `CAT=3`, `ROLE=4` and
  one-site-write rules `gather`, `condense`, `grow_catalyst`, `organize`, and
  `disrupt`.  The two structure predicates are `CAT` (catalyst) and `ROLE`.

The operational difference between the two families is represented by the
concrete `rule` functions and value predicates; the local-event core below is
shared.  Because an event has exactly one `write : Fin n` site, a successful
event can change at most that one site.  `first_writer_necessity` records the
consequence: a site cannot become active under a successful finite word unless
some event occurrence in the word writes it.  `autonomous_accumulation_lower_bound`
and `combined_structure_growth_lower_bound` turn that into event-count lower
bounds on newly active sites (and newly active scaffold/role or catalyst/role
sites) that hold for every finite site set, every value type, and every
deterministic uniform local rule.

Scope: finite asynchronous deterministic local-event worlds only.  No claim is
made about infinite-site worlds, stochastic rules, physical geometry, quantum
theory, gravity, agency, or evolutionary selection.
-/

namespace AutonomousOrganization.DialecticStage1

/-- A local event: read a declared list of sites, inspect the current value at
its single write site, and optionally write one replacement value there.
Returning `none` disables the event. -/
structure LocalEvent (n : Nat) (Q : Type) where
  read : List (Fin n)
  write : Fin n
  rule : List Q → Q → Option Q

/-- A global state is a finite site-indexed assignment.  No clock, metric,
topology, or time coordinate is part of the local-event state; any topology used
by a Stage-1 world enters only through the read lists of its events. -/
abbrev LocalState (n : Nat) (Q : Type) := Fin n → Q

/-- Apply one local event.  A disabled event returns `none`; an enabled event
returns a state in which only the event's `write` site might differ. -/
def applyEvent {n : Nat} {Q : Type} (x : LocalState n Q) (e : LocalEvent n Q) :
    Option (LocalState n Q) :=
  match e.rule (e.read.map x) (x e.write) with
  | none => none
  | some q => some (fun i => if i = e.write then q else x i)

/-- Execute a finite history word of local events, stopping at the first
disabled event (matching `run_word` in `autonomy_core.py`). -/
def runLocal {n : Nat} {Q : Type} (x : LocalState n Q) :
    List (LocalEvent n Q) → Option (LocalState n Q)
  | [] => some x
  | e :: es =>
      match applyEvent x e with
      | none => none
      | some y => runLocal y es

/-- One successful local event leaves every non-written site unchanged. -/
theorem applyEvent_eq_of_ne {n : Nat} {Q : Type} (x : LocalState n Q) (e : LocalEvent n Q)
    (y : LocalState n Q) (h : applyEvent x e = some y) (i : Fin n)
    (hne : i ≠ e.write) : y i = x i := by
  unfold applyEvent at h
  split at h
  · simp at h
  · injection h with hy
    subst hy
    simp [hne]

/-- If a site's `active` predicate changes from `false` to `true` over a
successful finite word, then some event occurrence in that word writes the
site.  This is the first-writer necessity: local events cannot alter an
unwritten site. -/
theorem new_active_mem_writes {n : Nat} {Q : Type} (active : Q → Bool)
    (x y : LocalState n Q) (word : List (LocalEvent n Q)) (i : Fin n)
    (h : runLocal x word = some y) (hx : active (x i) = false)
    (hy : active (y i) = true) :
    i ∈ word.map (fun e => e.write) := by
  induction word generalizing x with
  | nil =>
      simp [runLocal] at h
      subst h
      simp [hx] at hy
  | cons e es ih =>
      simp [runLocal] at h
      cases hstep : applyEvent x e with
      | none => simp [hstep] at h
      | some x' =>
          simp [hstep] at h
          by_cases hwrite : e.write = i
          · simp [List.mem_map, hwrite]
          · have hxi : x' i = x i :=
              applyEvent_eq_of_ne x e x' hstep i (Ne.symm hwrite)
            have hx' : active (x' i) = false := by simpa [hxi] using hx
            have hmem := ih x' h hx'
            apply List.mem_map.mpr
            rcases List.mem_map.mp hmem with ⟨e', he', hw'⟩
            exact ⟨e', List.mem_cons_of_mem e he', hw'⟩

/-- First-writer necessity in existential form: an inactive site that becomes
active under a successful word must be written by an event in the word. -/
theorem first_writer_necessity {n : Nat} {Q : Type} (active : Q → Bool)
    (x y : LocalState n Q) (word : List (LocalEvent n Q)) (i : Fin n)
    (h : runLocal x word = some y) (hx : active (x i) = false)
    (hy : active (y i) = true) :
    ∃ e ∈ word, e.write = i := by
  have hmem := new_active_mem_writes active x y word i h hx hy
  rcases List.mem_map.mp hmem with ⟨e, he, hw⟩
  exact ⟨e, he, hw⟩

/-- The set of sites satisfying an activity/role predicate in a state. -/
def activeSites {n : Nat} {Q : Type} (active : Q → Bool) (x : LocalState n Q) :
    Finset (Fin n) :=
  Finset.univ.filter (fun i => active (x i) = true)

/-- Number of active sites in a state. -/
def activeCount {n : Nat} {Q : Type} (active : Q → Bool) (x : LocalState n Q) : Nat :=
  (activeSites active x).card

/-- Sites that are active at the end of a word but were not active initially. -/
def newlyActiveSites {n : Nat} {Q : Type} (active : Q → Bool)
    (x y : LocalState n Q) : Finset (Fin n) :=
  activeSites active y \ activeSites active x

/-- Autonomous accumulation lower bound: the number of sites newly active after
a successful finite word is at most the word length.  Distinct newly active
sites require distinct event occurrences writing them, because one local event
writes exactly one site. -/
theorem autonomous_accumulation_lower_bound {n : Nat} {Q : Type} (active : Q → Bool)
    (x y : LocalState n Q) (word : List (LocalEvent n Q))
    (h : runLocal x word = some y) :
    (activeSites active y \ activeSites active x).card ≤ word.length := by
  have hsub : activeSites active y \ activeSites active x ⊆
      (word.map (fun e => e.write)).toFinset := by
    intro i hi
    rw [Finset.mem_sdiff] at hi
    have hy : active (y i) = true := by
      have hmem : i ∈ activeSites active y := hi.1
      simpa [activeSites] using hmem
    have hxnot : i ∉ activeSites active x := hi.2
    have hxfalse : active (x i) = false := by
      cases hv : active (x i) with
      | false => rfl
      | true =>
          exfalso
          apply hxnot
          simp [activeSites, hv]
    have hmem := new_active_mem_writes active x y word i h hxfalse hy
    simpa using hmem
  calc
    (activeSites active y \ activeSites active x).card
        ≤ ((word.map (fun e => e.write)).toFinset).card := Finset.card_le_card hsub
    _ ≤ (word.map (fun e => e.write)).length := List.toFinset_card_le _
    _ = word.length := by simp

/-- Named-form corollary: the number of newly active sites (active at the end
but not initially) is at most the word length. -/
theorem newly_active_sites_lower_bound {n : Nat} {Q : Type} (active : Q → Bool)
    (x y : LocalState n Q) (word : List (LocalEvent n Q))
    (h : runLocal x word = some y) :
    (newlyActiveSites active x y).card ≤ word.length :=
  autonomous_accumulation_lower_bound active x y word h

/-- Combined structure sites: sites satisfying either of two structure
predicates (for example `SCAF`/`ROLE` in the generational family or
`CAT`/`ROLE` in the resource-condensation family). -/
def structureSites {n : Nat} {Q : Type} (p q : Q → Bool) (x : LocalState n Q) :
    Finset (Fin n) :=
  Finset.univ.filter (fun i => p (x i) = true ∨ q (x i) = true)

/-- Combined structure growth lower bound for two structure predicates: the
number of sites that satisfy neither predicate initially but satisfy at least
one predicate after a successful word is at most the word length.  In
particular this applies to scaffold/role growth in `generational_organization.py`
and to catalyst/role growth in `resource_condensation.py`. -/
theorem combined_structure_growth_lower_bound {n : Nat} {Q : Type}
    (p q : Q → Bool) (x y : LocalState n Q) (word : List (LocalEvent n Q))
    (h : runLocal x word = some y) :
    ((structureSites p q y) \ (structureSites p q x)).card ≤ word.length := by
  have hEq : (structureSites p q y) \ (structureSites p q x) =
      activeSites (fun v => p v || q v) y \
        activeSites (fun v => p v || q v) x := by
    ext i
    simp [structureSites, activeSites]
  rw [hEq]
  exact autonomous_accumulation_lower_bound (fun v => p v || q v) x y word h

end AutonomousOrganization.DialecticStage1
