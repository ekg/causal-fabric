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
  The concrete `CondRuleTag`/`condRule` definitions below are the exact Lean
  versions of those Python lambdas, with the same threshold parameterization
  (`build_world(gather_threshold, condense_threshold)`; Stage-1 defaults are 2).
  `CondAdmissible` requires an event rule to be exactly one of these five rule
  functions, so an arbitrary constant structure-writing writer is excluded.
* `experiments/autonomous_organization/dialectic/stage1/adaptive_topology_organization.py`:
  family C has node-activity sites `0..n-1` and edge-register sites for pairs
  `i<j`, all carrying binary values.  `adaptive_topology_spanning_lower_bound`
  therefore uses site-indexed predicates `nodeActive edgeActive : Fin nsites →
  Q → Bool`, not value-only predicates: the same binary value can mean node
  active at a node site and edge active at an edge site.  The concrete binary
  witness below uses sites `0..3` for nodes and `4..9` for edges.

The operational difference between the families is represented by the concrete
`rule` functions and value predicates; the local-event core below is shared.
Because an event has exactly one `write : Fin n` site, a successful event can
change at most that one site.  `first_writer_necessity` records the consequence:
a site cannot become active under a successful finite word unless some event
occurrence in the word writes it.  `autonomous_accumulation_lower_bound`,
`combined_structure_growth_lower_bound`, and the site-indexed version
`site_indexed_combined_structure_growth_lower_bound` turn that into event-count
lower bounds held for every finite site set, every value type, and every
deterministic uniform local rule.  `condensation_priming_lower_bound` proves
the extra priming-write lower bound (`k + 1` events for `k ≥ 1` final structure
sites) for words composed of admissible resource-condensation rules and initial
tokens in `{VAC, RAW}`.  `adaptive_topology_spanning_lower_bound` derives
`2 * (Nnodes.card - 1)` for site-indexed adaptive topology-register worlds.
Both new theorems have explicit Lean witnesses showing their premises are
satisfiable and the bounds are attained.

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

/-! ### Site-indexed predicates and accumulation (used by the binary adaptive model) -/

/-- Site-indexed active sites: the activity predicate may depend on the site
index, as required for binary adaptive topology-register models where the same
value `1` at a node site and at an edge-register site means different things. -/
def activeSitesIdx {n : Nat} {Q : Type} (active : Fin n → Q → Bool)
    (x : LocalState n Q) : Finset (Fin n) :=
  Finset.univ.filter (fun i => active i (x i) = true)

/-- Site-indexed union of two site-indexed structure predicates. -/
def siteStructureSites {n : Nat} {Q : Type}
    (p q : Fin n → Q → Bool) (x : LocalState n Q) : Finset (Fin n) :=
  Finset.univ.filter (fun i => p i (x i) = true ∨ q i (x i) = true)

/-- Site-indexed first-writer necessity: if a site-indexed predicate changes
from false to true at site `i`, some event in the successful word writes `i`. -/
theorem site_new_active_mem_writes {n : Nat} {Q : Type}
    (active : Fin n → Q → Bool) (x y : LocalState n Q)
    (word : List (LocalEvent n Q)) (i : Fin n)
    (h : runLocal x word = some y) (hx : active i (x i) = false)
    (hy : active i (y i) = true) :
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
            have hx' : active i (x' i) = false := by simpa [hxi] using hx
            have hmem := ih x' h hx'
            apply List.mem_map.mpr
            rcases List.mem_map.mp hmem with ⟨e', he', hw'⟩
            exact ⟨e', List.mem_cons_of_mem e he', hw'⟩

/-- Site-indexed accumulation lower bound. -/
theorem site_indexed_accumulation_lower_bound {n : Nat} {Q : Type}
    (active : Fin n → Q → Bool) (x y : LocalState n Q)
    (word : List (LocalEvent n Q)) (h : runLocal x word = some y) :
    ((activeSitesIdx active y) \ (activeSitesIdx active x)).card ≤ word.length := by
  have hsub : (activeSitesIdx active y) \ (activeSitesIdx active x) ⊆
      (word.map (fun e => e.write)).toFinset := by
    intro i hi
    rw [Finset.mem_sdiff] at hi
    have hy : active i (y i) = true := by
      have hmem : i ∈ activeSitesIdx active y := hi.1
      simpa [activeSitesIdx] using hmem
    have hxnot : i ∉ activeSitesIdx active x := hi.2
    have hxfalse : active i (x i) = false := by
      cases hv : active i (x i) with
      | false => rfl
      | true =>
          exfalso
          apply hxnot
          simp [activeSitesIdx, hv]
    have hmem := site_new_active_mem_writes active x y word i h hxfalse hy
    simpa using hmem
  calc
    ((activeSitesIdx active y) \ (activeSitesIdx active x)).card
        ≤ ((word.map (fun e => e.write)).toFinset).card := Finset.card_le_card hsub
    _ ≤ (word.map (fun e => e.write)).length := List.toFinset_card_le _
    _ = word.length := by simp

/-- Site-indexed combined structure growth lower bound. -/
theorem site_indexed_combined_structure_growth_lower_bound {n : Nat} {Q : Type}
    (p q : Fin n → Q → Bool) (x y : LocalState n Q)
    (word : List (LocalEvent n Q)) (h : runLocal x word = some y) :
    ((siteStructureSites p q y) \ (siteStructureSites p q x)).card ≤ word.length := by
  have hEq : (siteStructureSites p q y) \ (siteStructureSites p q x) =
      (activeSitesIdx (fun i v => p i v || q i v) y) \
        (activeSitesIdx (fun i v => p i v || q i v) x) := by
    ext i
    simp [siteStructureSites, activeSitesIdx]
  rw [hEq]
  exact site_indexed_accumulation_lower_bound (fun i v => p i v || q i v) x y word h

/-! ### Shared first-event and duplicate-write helpers -/

/-- If a successful word changes a state from one with no `structure` site to one
with at least one `structure` site, there is a first event that creates the
first structure site.  The prefix before that event leaves no structure site,
and the event's rule returns a structure value. -/
lemma exists_first_structure_event {n : Nat} {Q : Type} (isStruct : Q → Bool)
    (x y : LocalState n Q) (word : List (LocalEvent n Q))
    (h : runLocal x word = some y) (hx : ∀ i, isStruct (x i) = false)
    (hy : ∃ i, isStruct (y i) = true) :
    ∃ (pre : List (LocalEvent n Q)) (e : LocalEvent n Q)
      (suf : List (LocalEvent n Q)) (s : LocalState n Q) (q : Q),
        word = pre ++ e :: suf ∧
        runLocal x pre = some s ∧
        (∀ i, isStruct (s i) = false) ∧
        e.rule (e.read.map s) (s e.write) = some q ∧
        isStruct q = true := by
  induction word generalizing x with
  | nil =>
      simp [runLocal] at h
      subst h
      simp [hx] at hy
  | cons e0 es ih =>
      simp [runLocal] at h
      cases hap : applyEvent x e0 with
      | none => simp [hap] at h
      | some x' =>
          simp [hap] at h
          by_cases hstruct : ∃ i, isStruct (x' i) = true
          · obtain ⟨i, hi⟩ := hstruct
            unfold applyEvent at hap
            cases hrule : e0.rule (e0.read.map x) (x e0.write) with
            | none => simp [hrule] at hap
            | some q =>
                simp [hrule] at hap
                refine ⟨[], e0, es, x, q, by simp, by simp [runLocal], hx, hrule, ?_⟩
                rw [← hap] at hi
                by_cases hie : i = e0.write
                · simpa [hie] using hi
                · have hfalse := hx i
                  simp [hie, hfalse] at hi
          · have hx' : ∀ i, isStruct (x' i) = false := by
              intro i
              cases hv : isStruct (x' i) with
              | false => rfl
              | true => exact absurd ⟨i, hv⟩ hstruct
            obtain ⟨pre, e, suf, s, q, hword, hpre, hs, hrule, hq⟩ := ih x' h hx'
            refine ⟨e0 :: pre, e, suf, s, q, ?_, ?_, hs, hrule, hq⟩
            · simp [hword]
            · simp [runLocal, hap, hpre]

/-- If a list contains a second occurrence of `w` (i.e. `w` remains after
erasing one occurrence), and every element of `S` occurs in the list, then
`S.card + 1 ≤ list.length`.  The remaining occurrence of `w` is an extra event
occurrence beyond the distinct write events needed for the elements of `S`. -/
lemma finset_card_succ_le_length_of_second_occurrence {α : Type}
    [DecidableEq α] [BEq α] [LawfulBEq α]
    (L : List α) (S : Finset α) (w : α)
    (hcover : ∀ a ∈ S, a ∈ L) (hsecond : w ∈ L.erase w) :
    S.card + 1 ≤ L.length := by
  have hmem : w ∈ L := List.mem_of_mem_erase hsecond
  have hsub : S ⊆ (L.erase w).toFinset := by
    intro a ha
    rw [List.mem_toFinset]
    by_cases hwa : a = w
    · subst hwa
      exact hsecond
    · exact (List.mem_erase_of_ne hwa).mpr (hcover a ha)
  have hcard : S.card ≤ (L.erase w).length :=
    le_trans (Finset.card_le_card hsub) (List.toFinset_card_le _)
  have hlen : (L.erase w).length = L.length - 1 := List.length_erase_of_mem hmem
  have hpos : 0 < L.length := List.length_pos_of_mem hmem
  rw [hlen] at hcard
  omega

/-! ### Resource condensation: admissible rule semantics and priming bound -/

/-- Python token values `VAC=0`, `RAW=1`, `DOUBLE=2`, `CAT=3`, `ROLE=4`. -/
def VAC : Nat := 0
def RAW : Nat := 1
def DOUBLE : Nat := 2
def CAT : Nat := 3
def ROLE : Nat := 4

/-- Old values accepted by `grow_catalyst` and `organize`: `{0, 1, 2}`. -/
def isPreCursorVal (v : Nat) : Bool := (v == VAC) || (v == RAW) || (v == DOUBLE)

/-- Structure values: `CAT` or `ROLE`. -/
def isStructureVal (v : Nat) : Bool := (v == CAT) || (v == ROLE)

/-- Primed value: `DOUBLE`, the output of `gather`. -/
def isPrimedVal (v : Nat) : Bool := (v == DOUBLE)

/-- Number of raw (`RAW`) neighbor values in an event read list. -/
def rawCount (reads : List Nat) : Nat :=
  (reads.filter (fun v => v == RAW)).length

/-- Whether a read list contains a `CAT` neighbor. -/
def readsHasCat (reads : List Nat) : Bool := reads.any (fun v => v == CAT)

/-- Whether a read list contains a `CAT` or `ROLE` neighbor. -/
def readsHasStructure (reads : List Nat) : Bool := reads.any isStructureVal

/-- Exact resource-condensation rule tags matching `resource_condensation.py`.
The `gather` and `condense` constructors carry the raw-neighbor threshold
parameters of `build_world` (Stage-1 defaults are 2). -/
inductive CondRuleTag
  | gather (threshold : Nat)
  | condense (threshold : Nat)
  | growCatalyst
  | organize
  | disrupt
  deriving DecidableEq, Repr

/-- Exact Lean action semantics for the five resource-condensation rules:
`gather` (`VAC` + raw count ≥ threshold -> `DOUBLE`), `condense` (`DOUBLE` +
raw count ≥ threshold -> `CAT`), `growCatalyst` (old in `{0,1,2}` + read `CAT`
-> `CAT`), `organize` (old in `{0,1,2}` + read `CAT` or `ROLE` -> `ROLE`), and
`disrupt` (-> `VAC`). -/
def condRule (tag : CondRuleTag) (reads : List Nat) (old : Nat) : Option Nat :=
  match tag with
  | .gather threshold =>
      if old = VAC ∧ threshold ≤ rawCount reads then some DOUBLE else none
  | .condense threshold =>
      if old = DOUBLE ∧ threshold ≤ rawCount reads then some CAT else none
  | .growCatalyst =>
      if isPreCursorVal old && readsHasCat reads then some CAT else none
  | .organize =>
      if isPreCursorVal old && readsHasStructure reads then some ROLE else none
  | .disrupt => some VAC

/-- An admissible condensation event uses exactly one of the five `condRule`
functions.  This is the restriction that excludes arbitrary constant
structure-writing events from the lower-bound theorem. -/
def CondAdmissible {n : Nat} (e : LocalEvent n Nat) : Prop :=
  ∃ tag : CondRuleTag, e.rule = condRule tag

/-- Convenience constructor for a concrete admissible condensation event. -/
def condEvent {n : Nat} (tag : CondRuleTag) (read : List (Fin n)) (write : Fin n) :
    LocalEvent n Nat :=
  { read := read, write := write, rule := condRule tag }

/-- Exact rule analysis: every output of an admissible condensation rule that
is a structure value (`CAT` or `ROLE`) either reads an already-structure neighbor
or overwrites an old `DOUBLE` (primed) value at the write site. -/
lemma condRule_structure_write {tag : CondRuleTag} {reads : List Nat} {old q : Nat}
    (h : condRule tag reads old = some q)
    (hq : isStructureVal q = true) :
    (∃ v ∈ reads, isStructureVal v = true) ∨ isPrimedVal old = true := by
  cases tag with
  | gather threshold =>
      by_cases hc : old = VAC ∧ threshold ≤ rawCount reads
      · simp [condRule, hc] at h
        subst h
        simp [isStructureVal, CAT, ROLE, DOUBLE] at hq
      · simp [condRule, hc] at h
  | condense threshold =>
      by_cases hc : old = DOUBLE ∧ threshold ≤ rawCount reads
      · simp [condRule, hc] at h
        have hold : old = DOUBLE := hc.1
        right
        simp [isPrimedVal, hold, DOUBLE]
      · simp [condRule, hc] at h
  | growCatalyst =>
      by_cases hc : isPreCursorVal old && readsHasCat reads
      · simp [condRule, hc] at h
        have hany : readsHasCat reads = true :=
          (Bool.and_eq_true _ _).mp hc |>.2
        rw [readsHasCat] at hany
        rcases List.any_eq_true.mp hany with ⟨v, hv, hvc⟩
        left
        refine ⟨v, hv, ?_⟩
        simp [isStructureVal, hvc]
      · simp [condRule, hc] at h
  | organize =>
      by_cases hc : isPreCursorVal old && readsHasStructure reads
      · simp [condRule, hc] at h
        have hany : readsHasStructure reads = true :=
          (Bool.and_eq_true _ _).mp hc |>.2
        rw [readsHasStructure] at hany
        rcases List.any_eq_true.mp hany with ⟨v, hv, hvs⟩
        exact Or.inl ⟨v, hv, hvs⟩
      · simp [condRule, hc] at h
  | disrupt =>
      simp [condRule] at h
      subst h
      simp [isStructureVal, VAC, CAT, ROLE] at hq

/-- Event-level form of the same rule analysis: for an admissible event applied
at state `s` and writing structure value `q`, either a read neighbor in `s` is
already structure or the old write-site value `s e.write` is primed (`DOUBLE`). -/
lemma admissible_structure_write_primed_or_neighbor {n : Nat}
    (e : LocalEvent n Nat) (s : LocalState n Nat) (q : Nat)
    (hadm : CondAdmissible e)
    (h : e.rule (e.read.map s) (s e.write) = some q)
    (hq : isStructureVal q = true) :
    (∃ j ∈ e.read, isStructureVal (s j) = true) ∨ isPrimedVal (s e.write) = true := by
  obtain ⟨tag, htag⟩ := hadm
  rw [htag] at h
  have hres := condRule_structure_write h hq
  rcases hres with ⟨v, hv, hsv⟩ | hp
  · left
    rcases List.mem_map.mp hv with ⟨j, hj, rfl⟩
    exact ⟨j, hj, hsv⟩
  · right
    exact hp

/-- Structure and primed predicates are disjoint on the Stage-1 token values. -/
lemma isStructureVal_primed_false (v : Nat) (h : isStructureVal v = true) :
    isPrimedVal v = false := by
  simp [isStructureVal, isPrimedVal, CAT, ROLE, DOUBLE] at h ⊢
  omega

/-- No admissible condensation rule can write `CAT` from an empty read list and
old `VAC`; this is the key non-admissibility fact for the auditor's constant
structure-writer counterexample. -/
lemma condRule_nil_vac_ne_cat (tag : CondRuleTag) :
    condRule tag [] VAC ≠ some CAT := by
  cases tag with
  | gather threshold =>
      by_cases hk : threshold = 0 <;>
        simp [condRule, rawCount, hk, VAC, RAW, DOUBLE, CAT]
  | condense threshold => simp [condRule, VAC, DOUBLE, CAT]
  | growCatalyst => simp [condRule, isPreCursorVal, readsHasCat, VAC, RAW, DOUBLE, CAT]
  | organize => simp [condRule, isPreCursorVal, readsHasStructure, VAC, RAW, DOUBLE, CAT]
  | disrupt => simp [condRule, VAC, CAT]

/-- The unrestricted constant structure-writing event with no reads is not
admissible.  This directly rules out the event that made the previous abstract
hypothesis inconsistent. -/
lemma constantCatEvent_not_admissible {n : Nat} (w : Fin n) :
    ¬ CondAdmissible
      ({ read := [], write := w, rule := fun _ _ => some CAT } : LocalEvent n Nat) := by
  rintro ⟨tag, htag⟩
  have hval : some CAT = condRule tag [] VAC := by
    have h := congrFun (congrFun htag ([] : List Nat)) VAC
    simpa using h
  exact condRule_nil_vac_ne_cat tag hval.symm

/-- Condensation priming lower bound: for a finite word of admissible
resource-condensation events starting from tokens in `{VAC, RAW}` (so there are
initially no structure sites and no primed `DOUBLE` sites), if the final state
has at least `k ≥ 1` structure sites (`CAT` or `ROLE`), then the word has length
at least `k + 1`.  The extra event is the `gather` priming write (`DOUBLE`) that
must precede the first structure-producing `condense` event.  There is no
universal quantification over arbitrary `LocalEvent`s: every event in `word` is
required to be `CondAdmissible`. -/
theorem condensation_priming_lower_bound {n : Nat}
    (x y : LocalState n Nat) (word : List (LocalEvent n Nat))
    (h : runLocal x word = some y)
    (hinit : ∀ i, x i = VAC ∨ x i = RAW)
    (hadm : ∀ e ∈ word, CondAdmissible e)
    (k : Nat) (hk : 1 ≤ k)
    (hcount : k ≤ (activeSites isStructureVal y).card) :
    k + 1 ≤ word.length := by
  have hxStruct : ∀ i, isStructureVal (x i) = false := by
    intro i
    rcases hinit i with hx | hx
    · simp [isStructureVal, CAT, ROLE, VAC, hx]
    · simp [isStructureVal, CAT, ROLE, RAW, hx]
  have hxPrimed : ∀ i, isPrimedVal (x i) = false := by
    intro i
    rcases hinit i with hx | hx
    · simp [isPrimedVal, DOUBLE, VAC, hx]
    · simp [isPrimedVal, DOUBLE, RAW, hx]
  have hcardpos : 1 ≤ (activeSites isStructureVal y).card := le_trans hk hcount
  have hy : ∃ i, isStructureVal (y i) = true := by
    have hpos : 0 < (activeSites isStructureVal y).card := by omega
    obtain ⟨i, hi⟩ := Finset.card_pos.mp hpos
    have hyi : isStructureVal (y i) = true := by simpa [activeSites] using hi
    exact ⟨i, hyi⟩
  obtain ⟨pre, e, suf, s, q, hword, hpre, hs, hrule, hq⟩ :=
    exists_first_structure_event isStructureVal x y word h hxStruct hy
  have hemem : e ∈ word := by
    rw [hword]
    simp
  have hstepres := admissible_structure_write_primed_or_neighbor e s q
    (hadm e hemem) hrule hq
  have hnotneighbor : ¬ (∃ j ∈ e.read, isStructureVal (s j) = true) := by
    rintro ⟨j, _hjread, hjstruct⟩
    have hsf : isStructureVal (s j) = false := hs j
    simp [hsf] at hjstruct
  have hprimS : isPrimedVal (s e.write) = true := by
    rcases hstepres with hn | hp
    · exfalso
      exact hnotneighbor hn
    · exact hp
  have hprimMem : e.write ∈ pre.map (fun ev => ev.write) :=
    new_active_mem_writes isPrimedVal x s pre e.write hpre (hxPrimed e.write) hprimS
  let L : List (Fin n) := word.map (fun ev => ev.write)
  let S : Finset (Fin n) := activeSites isStructureVal y
  have hcover : ∀ a ∈ S, a ∈ L := by
    intro a ha
    have hay : isStructureVal (y a) = true := by simpa [S, activeSites] using ha
    exact new_active_mem_writes isStructureVal x y word a h (hxStruct a) hay
  have hLdecomp : L = pre.map (fun ev => ev.write) ++
      e.write :: suf.map (fun ev => ev.write) := by
    dsimp [L]
    rw [hword]
    simp
  have hcountpre : 1 ≤ List.count e.write (pre.map (fun ev => ev.write)) :=
    Nat.succ_le_of_lt (List.count_pos_iff.mpr hprimMem)
  have hcount2 : 2 ≤ List.count e.write L := by
    rw [hLdecomp, List.count_append]
    have hcons : List.count e.write
        (e.write :: suf.map (fun ev => ev.write)) =
        List.count e.write (suf.map (fun ev => ev.write)) + 1 := by
      rw [List.count_cons_self]
    rw [hcons]
    omega
  have hsecond : e.write ∈ L.erase e.write := by
    apply List.count_pos_iff.mp
    rw [List.count_erase]
    simp
    omega
  have hbound := finset_card_succ_le_length_of_second_occurrence L S e.write hcover hsecond
  have hLlen : L.length = word.length := by simp [L]
  rw [hLlen] at hbound
  dsimp [S] at hbound
  omega

/-- Concrete path-`n=6` condensation witness state indices. -/
def f6 (k : Nat) (hk : k < 6) : Fin 6 := ⟨k, hk⟩

def cx0 : Fin 6 := f6 0 (by decide)
def cx1 : Fin 6 := f6 1 (by decide)
def cx2 : Fin 6 := f6 2 (by decide)
def cx3 : Fin 6 := f6 3 (by decide)
def cx5 : Fin 6 := f6 5 (by decide)

/-- Initial state `[RAW, VAC, RAW, VAC, VAC, VAC]` matching
`resource_condensation.initial_states("path")["intact"]`. -/
def condInit : LocalState 6 Nat :=
  fun i => if i = cx0 then RAW else if i = cx2 then RAW else VAC

def g1 : LocalEvent 6 Nat := condEvent (.gather 2) [cx0, cx2] cx1
def c1 : LocalEvent 6 Nat := condEvent (.condense 2) [cx0, cx2] cx1
def g2 : LocalEvent 6 Nat := condEvent .growCatalyst [cx1, cx3] cx2
def o0 : LocalEvent 6 Nat := condEvent .organize [cx1] cx0
def d5 : LocalEvent 6 Nat := condEvent .disrupt [] cx5

/-- A tight 4-event word on the path: gather(1) -> condense(1) -> grow(2) ->
organize(0), producing 3 structure sites (CAT at 1, CAT at 2, ROLE at 0). -/
def condWord : List (LocalEvent 6 Nat) := [g1, c1, g2, o0]

def condFinal : LocalState 6 Nat :=
  fun i => if i = cx0 then ROLE else if i = cx1 then CAT else if i = cx2 then CAT else VAC

theorem cond_run_witness : runLocal condInit condWord = some condFinal := by decide

theorem cond_disrupt_run_witness : runLocal condInit [d5] = some condInit := by decide

theorem cond_admissible_witness : ∀ e ∈ condWord, CondAdmissible e := by
  intro e he
  simp [condWord] at he
  rcases he with rfl | rfl | rfl | rfl
  · exact ⟨.gather 2, rfl⟩
  · exact ⟨.condense 2, rfl⟩
  · exact ⟨.growCatalyst, rfl⟩
  · exact ⟨.organize, rfl⟩

theorem cond_init_witness : ∀ i, condInit i = VAC ∨ condInit i = RAW := by
  intro i
  by_cases h0 : i = cx0
  · simp [condInit, h0]
  · by_cases h2 : i = cx2
    · simp [condInit, h2]
    · simp [condInit, h0, h2]

theorem cond_structure_count : (activeSites isStructureVal condFinal).card = 3 := by decide

/-- Explicit evaluation of all five admissible rule functions, showing the Lean
semantics matches the executable condensation rules (including default
thresholds 2 and the unconstrained `disrupt` write to `VAC`). -/
theorem cond_rule_examples :
    condRule .disrupt [RAW, CAT] DOUBLE = some VAC ∧
    condRule (.gather 2) [RAW, RAW] VAC = some DOUBLE ∧
    condRule (.condense 2) [RAW, RAW] DOUBLE = some CAT ∧
    condRule .growCatalyst [RAW, CAT] RAW = some CAT ∧
    condRule .organize [ROLE, VAC] DOUBLE = some ROLE := by
  decide

/-- The condensation lower bound applies to the explicit witness and is tight:
3 final structure sites require 4 events, and the witness has 4 events. -/
theorem condensation_witness_lower_bound : 3 + 1 ≤ condWord.length :=
  condensation_priming_lower_bound condInit condFinal condWord cond_run_witness
    cond_init_witness cond_admissible_witness 3 (by decide) (by decide)

/-! ### Adaptive topology spanning: site-indexed predicates and binary witness -/

/-- Adaptive topology spanning lower bound: with site-indexed node/edge activity
predicates on disjoint node and edge site sets, initially at most one
node-active site and no edge-active site, any successful word ending with all
nodes in `Nnodes` active and at least `Nnodes.card - 1` edge-active sites in
`Nedges` has length at least `2 * (Nnodes.card - 1)`.  The count is the sum of
at least `Nnodes.card - 1` newly active node sites and `Nnodes.card - 1` newly
active edge sites, and follows from the site-indexed combined structure growth
bound.  Connectivity is not assumed by this count lower bound. -/
theorem adaptive_topology_spanning_lower_bound {nsites : Nat} {Q : Type}
    (nodeActive edgeActive : Fin nsites → Q → Bool)
    (x y : LocalState nsites Q) (word : List (LocalEvent nsites Q))
    (h : runLocal x word = some y)
    (Nnodes Nedges : Finset (Fin nsites))
    (hpartition : Disjoint Nnodes Nedges)
    (hinitNode : (activeSitesIdx nodeActive x).card ≤ 1)
    (hinitEdge : ∀ i, edgeActive i (x i) = false)
    (hfinalNodes : ∀ i ∈ Nnodes, nodeActive i (y i) = true)
    (hfinalEdges : Nnodes.card - 1 ≤
      (Nedges.filter (fun i => edgeActive i (y i) = true)).card) :
    2 * (Nnodes.card - 1) ≤ word.length := by
  let Eact : Finset (Fin nsites) :=
    Nedges.filter (fun i => edgeActive i (y i) = true)
  let U : Finset (Fin nsites) := Nnodes ∪ Eact
  let Sx : Finset (Fin nsites) := siteStructureSites nodeActive edgeActive x
  let Sy : Finset (Fin nsites) := siteStructureSites nodeActive edgeActive y
  have hEact_ge : Nnodes.card - 1 ≤ Eact.card := by
    simpa [Eact] using hfinalEdges
  have hdisjE : Disjoint Nnodes Eact := by
    rw [Finset.disjoint_left]
    intro i hiN hiE
    have hiNedges : i ∈ Nedges := (Finset.mem_filter.mp hiE).1
    exact (Finset.disjoint_left.mp hpartition) hiN hiNedges
  have hUcard : U.card = Nnodes.card + Eact.card := by
    dsimp [U]
    exact Finset.card_union_of_disjoint hdisjE
  have hUcontains : U ⊆ Sy := by
    intro i hi
    rw [Finset.mem_union] at hi
    rcases hi with hiN | hiE
    · have hnode := hfinalNodes i hiN
      simp [Sy, siteStructureSites, hnode]
    · have hedge := (Finset.mem_filter.mp hiE).2
      simp [Sy, siteStructureSites, hedge]
  have hSxEq : Sx = activeSitesIdx nodeActive x := by
    dsimp [Sx]
    ext i
    simp [siteStructureSites, activeSitesIdx, hinitEdge i]
  have hSxcard : Sx.card ≤ 1 := by
    rw [hSxEq]
    exact hinitNode
  have hUsubNew : U \ Sx ⊆ Sy \ Sx := by
    intro i hi
    rw [Finset.mem_sdiff] at hi
    rw [Finset.mem_sdiff]
    exact ⟨hUcontains hi.1, hi.2⟩
  have hcardNew : (U \ Sx).card ≤ (Sy \ Sx).card :=
    Finset.card_le_card hUsubNew
  have hUsdiff : (U \ Sx).card = U.card - (Sx ∩ U).card :=
    Finset.card_sdiff
  have hinter_le : (Sx ∩ U).card ≤ 1 :=
    le_trans (Finset.card_le_card Finset.inter_subset_left) hSxcard
  have hUdiffLower : U.card - 1 ≤ (U \ Sx).card := by
    rw [hUsdiff]
    exact Nat.sub_le_sub_left hinter_le U.card
  have hsumLower : Nnodes.card + (Nnodes.card - 1) ≤ U.card := by
    rw [hUcard]
    omega
  have htwoLower : 2 * (Nnodes.card - 1) ≤ U.card - 1 := by omega
  have hnewLower : 2 * (Nnodes.card - 1) ≤ (Sy \ Sx).card :=
    le_trans (le_trans htwoLower hUdiffLower) hcardNew
  have hcombined := site_indexed_combined_structure_growth_lower_bound
    nodeActive edgeActive x y word h
  have hcombined' : (Sy \ Sx).card ≤ word.length := by
    simpa [Sy, Sx] using hcombined
  exact le_trans hnewLower hcombined'

/-- Concrete binary adaptive topology-register witness: `n=4`, sites `0..9`,
node sites `0..3`, edge-register sites `4..9` for pairs in the order
`01,02,03,12,13,23`. -/
abbrev AdaState := LocalState 10 Bool

/-- Site-indexed node activity: active iff the site is a node site and the
binary value is `true`. -/
def adaNodeActive (i : Fin 10) (v : Bool) : Bool :=
  decide (i.val < 4) && v

/-- Site-indexed edge activity: active iff the site is an edge-register site
and the binary value is `true`. -/
def adaEdgeActive (i : Fin 10) (v : Bool) : Bool :=
  decide (4 ≤ i.val) && v

/-- Exact `bond_{ij}` rule: active source node, inactive target node, and off
edge register -> edge on (`true`). -/
def adaBondRule (reads : List Bool) (old : Bool) : Option Bool :=
  match reads with
  | a :: b :: _e :: _ => if a && (!b) && (!old) then some true else none
  | _ => none

/-- Exact `activate_{ij}` rule: active source node and on edge register ->
target node active (`true`). -/
def adaActivateRule (reads : List Bool) (_old : Bool) : Option Bool :=
  match reads with
  | a :: e :: _ => if a && e then some true else none
  | _ => none

def adaBondEvent (ri rj re wi : Fin 10) : LocalEvent 10 Bool :=
  { read := [ri, rj, re], write := wi, rule := adaBondRule }

def adaActivateEvent (ri re wi : Fin 10) : LocalEvent 10 Bool :=
  { read := [ri, re], write := wi, rule := adaActivateRule }

def a0 : Fin 10 := ⟨0, by decide⟩
def a1 : Fin 10 := ⟨1, by decide⟩
def a2 : Fin 10 := ⟨2, by decide⟩
def a3 : Fin 10 := ⟨3, by decide⟩
def a4 : Fin 10 := ⟨4, by decide⟩
def a7 : Fin 10 := ⟨7, by decide⟩
def a9 : Fin 10 := ⟨9, by decide⟩

def adaInit : AdaState := fun i => i == a0

def adaFinal : AdaState := fun i =>
  i == a0 || i == a1 || i == a2 || i == a3 || i == a4 || i == a7 || i == a9

/-- Path-chain witness `bond_01, activate_01, bond_12, activate_12, bond_23,
activate_23`, exactly matching `PATH_WITNESS` in
`adaptive_topology_organization.py` for `n=4`. -/
def adaWord : List (LocalEvent 10 Bool) :=
  [ adaBondEvent a0 a1 a4 a4,
    adaActivateEvent a0 a4 a1,
    adaBondEvent a1 a2 a7 a7,
    adaActivateEvent a1 a7 a2,
    adaBondEvent a2 a3 a9 a9,
    adaActivateEvent a2 a9 a3 ]

def adaNnodes : Finset (Fin 10) :=
  Finset.univ.filter (fun i => i.val < 4)

def adaNedges : Finset (Fin 10) :=
  Finset.univ.filter (fun i => 4 ≤ i.val)

theorem ada_run_witness : runLocal adaInit adaWord = some adaFinal := by decide

theorem ada_hpartition : Disjoint adaNnodes adaNedges := by
  rw [Finset.disjoint_left]
  intro i hiN hiE
  simp [adaNnodes, adaNedges] at hiN hiE
  omega

theorem ada_hinitNode : (activeSitesIdx adaNodeActive adaInit).card ≤ 1 := by decide

theorem ada_hinitEdge : ∀ i, adaEdgeActive i (adaInit i) = false := by decide

theorem ada_hfinalNodes : ∀ i ∈ adaNnodes, adaNodeActive i (adaFinal i) = true := by
  decide

theorem ada_hfinalEdges : adaNnodes.card - 1 ≤
    (adaNedges.filter (fun i => adaEdgeActive i (adaFinal i) = true)).card := by
  decide

/-- The adaptive spanning theorem applies to the concrete binary model with
`n=4` nodes, 3 active edges, and a valid 6-event run; the bound is tight. -/
theorem adaptive_witness_lower_bound : 2 * (adaNnodes.card - 1) ≤ adaWord.length :=
  adaptive_topology_spanning_lower_bound adaNodeActive adaEdgeActive adaInit adaFinal
    adaWord ada_run_witness adaNnodes adaNedges ada_hpartition ada_hinitNode
    ada_hinitEdge ada_hfinalNodes ada_hfinalEdges

theorem ada_witness_counts :
    adaNnodes.card = 4 ∧
    (adaNedges.filter (fun i => adaEdgeActive i (adaFinal i) = true)).card = 3 ∧
    adaWord.length = 6 := by
  decide

end AutonomousOrganization.DialecticStage1
