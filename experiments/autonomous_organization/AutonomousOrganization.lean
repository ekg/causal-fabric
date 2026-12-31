import Mathlib.Data.Fintype.Basic
import Mathlib.Data.Finset.Card

/-!
  Autonomous Organization — local first-writer and cumulative lower-bound theorem.

  Finite asynchronous local-event semantics: an event reads declared sites and
  writes at most one site.  Theorems (no sorry/admit/custom axioms):
  * `first_writer_necessity`: if a site's active predicate changes from false to
    true along a finite event word, some event in the word writes that site.
  * `autonomous_accumulation_lower_bound`: the number of sites newly active at
    the end of a word is at most the word length, because each newly active
    site must be written by a distinct local-event occurrence.

  This formalizes the local necessity behind autonomous persistent structures:
  no structure/role can appear without a local write, and accumulating k new
  scaffold/role sites costs at least k local events.
-/

namespace AutonomousOrganization

structure LocalEvent (n : Nat) (Q : Type) where
  read : List (Fin n)
  write : Fin n
  rule : List Q → Q → Option Q

abbrev LocalState (n : Nat) (Q : Type) := Fin n → Q

def applyEvent {n : Nat} {Q : Type} (x : LocalState n Q) (e : LocalEvent n Q) :
    Option (LocalState n Q) :=
  match e.rule (e.read.map x) (x e.write) with
  | none => none
  | some q => some (fun i => if i = e.write then q else x i)

def runLocal {n : Nat} {Q : Type} (x : LocalState n Q) :
    List (LocalEvent n Q) → Option (LocalState n Q)
  | [] => some x
  | e :: es =>
      match applyEvent x e with
      | none => none
      | some y => runLocal y es

theorem applyEvent_eq_of_ne {n : Nat} {Q : Type} (x : LocalState n Q) (e : LocalEvent n Q)
    (y : LocalState n Q) (h : applyEvent x e = some y) (i : Fin n)
    (hne : i ≠ e.write) : y i = x i := by
  unfold applyEvent at h
  split at h
  · simp at h
  · injection h with hy
    subst hy
    simp [hne]

theorem new_active_mem_writes {n : Nat} {Q : Type} (active : Q → Bool) (x y : LocalState n Q)
    (word : List (LocalEvent n Q)) (i : Fin n)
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
          · have hxi : x' i = x i := applyEvent_eq_of_ne x e x' hstep i (Ne.symm hwrite)
            have hx' : active (x' i) = false := by simpa [hxi] using hx
            have hmem := ih x' h hx'
            apply List.mem_map.mpr
            rcases List.mem_map.mp hmem with ⟨e', he', hw'⟩
            exact ⟨e', List.mem_cons_of_mem e he', hw'⟩

theorem first_writer_necessity {n : Nat} {Q : Type} (active : Q → Bool)
    (x y : LocalState n Q) (word : List (LocalEvent n Q)) (i : Fin n)
    (h : runLocal x word = some y) (hx : active (x i) = false)
    (hy : active (y i) = true) :
    ∃ e ∈ word, e.write = i := by
  have hmem := new_active_mem_writes active x y word i h hx hy
  rcases List.mem_map.mp hmem with ⟨e, he, hw⟩
  exact ⟨e, he, hw⟩

def activeSites {n : Nat} {Q : Type} (active : Q → Bool) (x : LocalState n Q) :
    Finset (Fin n) :=
  Finset.univ.filter (fun i => active (x i) = true)

def activeCount {n : Nat} {Q : Type} (active : Q → Bool) (x : LocalState n Q) : Nat :=
  (activeSites active x).card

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

end AutonomousOrganization
