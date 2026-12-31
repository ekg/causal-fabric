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
deterministic uniform local rule.  `condensation_priming_lower_bound` adds the
extra priming-write event lower bound for resource condensation's `k+r+1` law
(with `CAT ∨ ROLE` as structure and `DOUBLE` as primed);
`adaptive_topology_spanning_lower_bound` derives the node+edge activation lower
bound `2 * (Nnodes.card - 1)` for adaptive topology-register worlds.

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

/-! ### Helper lemmas for the two new lower bounds -/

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

/-- Condensation priming lower bound: in a finite local-event world with
disjoint `structure` and `primed` predicates, initially no structure and no
primed sites, and where a new structure value at a site requires either some
read neighbour already satisfying `structure` or the site's previous value
satisfying `primed`, any successful word ending with at least `k ≥ 1`
structure sites has length at least `k + 1`.  This is the abstract `k + r + 1`
condensation lower bound with `k` total structure sites (the extra event is the
priming write that must precede the first structure-producing event). -/
theorem condensation_priming_lower_bound {n : Nat} {Q : Type}
    (isStruct primed : Q → Bool) (x y : LocalState n Q)
    (word : List (LocalEvent n Q)) (h : runLocal x word = some y)
    (hdisj : ∀ v : Q, isStruct v = true → primed v = false)
    (hxStruct : ∀ i, isStruct (x i) = false)
    (hxPrimed : ∀ i, primed (x i) = false)
    (hstep : ∀ (s : LocalState n Q) (e : LocalEvent n Q) (q : Q),
      e.rule (e.read.map s) (s e.write) = some q → isStruct q = true →
        (∃ j ∈ e.read, isStruct (s j) = true) ∨ primed (s e.write) = true)
    (k : Nat) (hk : 1 ≤ k)
    (hcount : k ≤ (activeSites isStruct y).card) :
    k + 1 ≤ word.length := by
  have hcardpos : 1 ≤ (activeSites isStruct y).card := le_trans hk hcount
  have hy : ∃ i, isStruct (y i) = true := by
    have hpos : 0 < (activeSites isStruct y).card := by omega
    obtain ⟨i, hi⟩ := Finset.card_pos.mp hpos
    have hyi : isStruct (y i) = true := by simpa [activeSites] using hi
    exact ⟨i, hyi⟩
  obtain ⟨pre, e, suf, s, q, hword, hpre, hs, hrule, hq⟩ :=
    exists_first_structure_event isStruct x y word h hxStruct hy
  have hstepres := hstep s e q hrule hq
  have hnotneighbor : ¬ (∃ j ∈ e.read, isStruct (s j) = true) := by
    rintro ⟨j, _hjread, hjstruct⟩
    have hsf : isStruct (s j) = false := hs j
    simp [hsf] at hjstruct
  have hprimS : primed (s e.write) = true := by
    rcases hstepres with hn | hp
    · exact absurd hn hnotneighbor
    · exact hp
  have _hdisjUse : ∀ v : Q, primed v = true → isStruct v = false := by
    intro v hv
    cases hsv : isStruct v with
    | false => rfl
    | true =>
        exfalso
        have hfalse : primed v = false := hdisj v hsv
        exact absurd hv (by simp [hfalse])
  have hprimMem : e.write ∈ pre.map (fun ev => ev.write) :=
    new_active_mem_writes primed x s pre e.write hpre (hxPrimed e.write) hprimS
  let L : List (Fin n) := word.map (fun ev => ev.write)
  let S : Finset (Fin n) := activeSites isStruct y
  have hcover : ∀ a ∈ S, a ∈ L := by
    intro a ha
    have hay : isStruct (y a) = true := by simpa [S, activeSites] using ha
    exact new_active_mem_writes isStruct x y word a h (hxStruct a) hay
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

/-- Adaptive topology spanning lower bound: in a finite local-event world with
disjoint node/edge registers and disjoint `nodeActive`/`edgeActive` predicates,
initially no edge-active site and at most one node-active site, any successful
word ending with all nodes in `Nnodes` active and at least `Nnodes.card - 1`
edge-active sites in `Nedges` has length at least `2 * (Nnodes.card - 1)`.
The count is the sum of at least `Nnodes.card - 1` newly active node sites and
`Nnodes.card - 1` newly active edge sites, and follows from
`combined_structure_growth_lower_bound`. -/
theorem adaptive_topology_spanning_lower_bound {nsites : Nat} {Q : Type}
    (nodeActive edgeActive : Q → Bool)
    (x y : LocalState nsites Q) (word : List (LocalEvent nsites Q))
    (h : runLocal x word = some y)
    (Nnodes Nedges : Finset (Fin nsites))
    (hpartition : Disjoint Nnodes Nedges)
    (hpredDisj : ∀ v : Q, nodeActive v = true → edgeActive v = false)
    (hinitNode : (activeSites nodeActive x).card ≤ 1)
    (hinitEdge : ∀ i, edgeActive (x i) = false)
    (hfinalNodes : ∀ i ∈ Nnodes, nodeActive (y i) = true)
    (hfinalEdges : Nnodes.card - 1 ≤
      (Nedges.filter (fun i => edgeActive (y i) = true)).card) :
    2 * (Nnodes.card - 1) ≤ word.length := by
  let Eact : Finset (Fin nsites) :=
    Nedges.filter (fun i => edgeActive (y i) = true)
  let U : Finset (Fin nsites) := Nnodes ∪ Eact
  let Sx : Finset (Fin nsites) := structureSites nodeActive edgeActive x
  let Sy : Finset (Fin nsites) := structureSites nodeActive edgeActive y
  have hEact_ge : Nnodes.card - 1 ≤ Eact.card := by
    simpa [Eact] using hfinalEdges
  have hdisjE : Disjoint Nnodes Eact := by
    rw [Finset.disjoint_left]
    intro i hiN hiE
    have hiNedges : i ∈ Nedges := (Finset.mem_filter.mp hiE).1
    have hNodeActive := hfinalNodes i hiN
    have hEdgeActive := (Finset.mem_filter.mp hiE).2
    have _hval := hpredDisj (y i) hNodeActive
    exact (Finset.disjoint_left.mp hpartition) hiN hiNedges
  have hUcard : U.card = Nnodes.card + Eact.card := by
    dsimp [U]
    exact Finset.card_union_of_disjoint hdisjE
  have hUcontains : U ⊆ Sy := by
    intro i hi
    rw [Finset.mem_union] at hi
    rcases hi with hiN | hiE
    · have hnode := hfinalNodes i hiN
      simp [Sy, structureSites, hnode]
    · have hedge := (Finset.mem_filter.mp hiE).2
      simp [Sy, structureSites, hedge]
  have hSxEq : Sx = activeSites nodeActive x := by
    dsimp [Sx]
    ext i
    simp [structureSites, activeSites, hinitEdge i]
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
  have hcombined := combined_structure_growth_lower_bound
    nodeActive edgeActive x y word h
  have hcombined' : (Sy \ Sx).card ≤ word.length := by
    simpa [Sy, Sx] using hcombined
  exact le_trans hnewLower hcombined'

end AutonomousOrganization.DialecticStage1
