import NecessaryOrganizationMathlib.Round25.CausalTimeVarying
import NecessaryOrganizationMathlib.Round25.CausalOperationalGeneral
import NecessaryOrganizationMathlib.Round25.CausalProjectiveOperational

/-!
# Round-26 remediation of the Round-25 phased-encoder defect

The historical `Round25.CausalTimeVarying.PhasedCausalEncoder` combines a finite
`CausalEncoder.State` with a `phase : State → Nat` advancing by one on every
step.  For every nonempty source alphabet this structure is uninhabited: a
finite nonempty state space has a maximum phase, whose successor must have
strictly larger phase.  We record this impossibility theorem as the preserved
counterexample/retraction and replace the model by an unrestricted state type
with finite state slices at each local causal phase, for which an inhabited
example and a genuine nonstationary memory lower bound are proved.
-/

namespace NecessaryOrganizationMathlib
namespace Round26
namespace CausalTimeVaryingRemediation

open NecessaryOrganizationMathlib.Round25.CausalOperational
open NecessaryOrganizationMathlib.Round25.CausalOperationalGeneral
open NecessaryOrganizationMathlib.Round25.CausalOperationalCollision
open NecessaryOrganizationMathlib.Round25.CausalTimeVarying
open NecessaryOrganizationMathlib.Round25.CausalProjectiveOperational

universe u

/-- Historical defect recorded as a formal impossibility theorem: no
`PhasedCausalEncoder` exists when the source alphabet is nonempty. -/
theorem phasedCausalEncoder_impossible {q m : Nat} (hq : 0 < q) :
    IsEmpty (PhasedCausalEncoder q m) := by
  classical
  refine ⟨fun e => ?_⟩
  have : Nonempty e.enc.State := ⟨e.enc.init⟩
  let S : Finset Nat := Finset.univ.image e.phase
  have hS : S.Nonempty := by
    refine ⟨e.phase e.enc.init, ?_⟩
    exact Finset.mem_image.mpr ⟨e.enc.init, Finset.mem_univ _, rfl⟩
  let M : Nat := S.max' hS
  have hM : M ∈ S := Finset.max'_mem S hS
  rcases Finset.mem_image.mp hM with ⟨s, _, hs⟩
  let x : Fin q × Fin q := (⟨0, hq⟩, ⟨0, hq⟩)
  have hnext : e.phase (e.enc.step s x) = e.phase s + 1 := e.phase_step s x
  have hmem : e.phase s + 1 ∈ S := by
    exact Finset.mem_image.mpr ⟨e.enc.step s x, Finset.mem_univ _, hnext⟩
  have hle : e.phase s + 1 ≤ M := Finset.le_max' S (e.phase s + 1) hmem
  omega

/-- The Round-25 phase-slice theorem is therefore vacuous for every nonempty
source alphabet; this theorem records that fact explicitly. -/
theorem historical_phased_memory_lower_bound_vacuous {q m : Nat} (hq : 0 < q) :
    ¬ Nonempty (PhasedCausalEncoder q m) := by
  intro h
  exact (phasedCausalEncoder_impossible (q := q) (m := m) hq).false h.some

/-- Unrestricted-state operational encoder with a derived local phase that
advances on each step and finitely many states in each phase slice.  No global
finiteness of the whole state type is assumed. -/
structure ReachableSliceEncoder (q m : Nat) where
  State : Type u
  phase : State → Nat
  init : State
  phase_init : phase init = 0
  step : State → Fin q × Fin q → State
  phase_step : ∀ (s : State) (x : Fin q × Fin q),
    phase (step s x) = phase s + 1
  out : Fin m → State → Fin q × Fin q → Fin q
  finite_slice : ∀ t : Nat, Fintype {s : State // phase s = t}

/-- An explicit inhabited reachable-slice encoder: state is a local phase
counter paired with a trivial finite slice, with no claim that the whole state
type is finite. -/
noncomputable def trivialSliceEncoder {q m : Nat} (hq : 0 < q) :
    ReachableSliceEncoder q m where
  State := Nat × Fin 1
  phase := fun s => s.1
  init := (0, ⟨0, by decide⟩)
  phase_init := rfl
  step := fun s _ => (s.1 + 1, s.2)
  phase_step := by intro s x; rfl
  out := fun _ _ _ => ⟨0, hq⟩
  finite_slice := by
    intro t
    let e : {s : Nat × Fin 1 // s.1 = t} ≃ Fin 1 :=
      { toFun := fun s => s.1.2
        invFun := fun b => ⟨(t, b), rfl⟩
        left_inv := by
          intro s
          rcases s with ⟨⟨n, b⟩, h⟩
          subst h
          rfl
        right_inv := by intro b; rfl }
    exact Fintype.ofEquiv (Fin 1) e.symm

theorem trivialSliceEncoder_inhabited {q m : Nat} (hq : 0 < q) :
    Nonempty (ReachableSliceEncoder.{0} q m) :=
  ⟨trivialSliceEncoder (q := q) (m := m) hq⟩

/-- Apply a finite input list to a reachable-slice encoder. -/
def rsApply {q m : Nat} (e : ReachableSliceEncoder q m) (s : e.State) :
    List (Fin q × Fin q) → e.State
  | [] => s
  | x :: xs => rsApply e (e.step s x) xs

/-- Output list along a finite input list. -/
def rsOutList {q m : Nat} (e : ReachableSliceEncoder q m) (s : e.State)
    (i : Fin m) : List (Fin q × Fin q) → List (Fin q)
  | [] => []
  | x :: xs => e.out i s x :: rsOutList e (e.step s x) i xs

@[simp] theorem rsApply_nil {q m : Nat} (e : ReachableSliceEncoder q m) (s : e.State) :
    rsApply e s [] = s := rfl
@[simp] theorem rsApply_cons {q m : Nat} (e : ReachableSliceEncoder q m) (s : e.State)
    (x : Fin q × Fin q) (xs : List (Fin q × Fin q)) :
    rsApply e s (x :: xs) = rsApply e (e.step s x) xs := rfl
@[simp] theorem rsOutList_nil {q m : Nat} (e : ReachableSliceEncoder q m) (s : e.State)
    (i : Fin m) : rsOutList e s i [] = [] := rfl
@[simp] theorem rsOutList_cons {q m : Nat} (e : ReachableSliceEncoder q m) (s : e.State)
    (i : Fin m) (x : Fin q × Fin q) (xs : List (Fin q × Fin q)) :
    rsOutList e s i (x :: xs) = e.out i s x :: rsOutList e (e.step s x) i xs := rfl

theorem rsApply_append {q m : Nat} (e : ReachableSliceEncoder q m) (s : e.State)
    (a b : List (Fin q × Fin q)) :
    rsApply e s (a ++ b) = rsApply e (rsApply e s a) b := by
  induction a generalizing s with
  | nil => simp
  | cons x xs ih => simp [rsApply, ih]

theorem rsOutList_append {q m : Nat} (e : ReachableSliceEncoder q m) (s : e.State)
    (i : Fin m) (a b : List (Fin q × Fin q)) :
    rsOutList e s i (a ++ b) = rsOutList e s i a ++ rsOutList e (rsApply e s a) i b := by
  induction a generalizing s with
  | nil => simp
  | cons x xs ih => simp [rsOutList, rsApply, ih]

theorem rsOutList_length {q m : Nat} (e : ReachableSliceEncoder q m) (s : e.State)
    (i : Fin m) : ∀ l : List (Fin q × Fin q), (rsOutList e s i l).length = l.length := by
  intro l
  induction l generalizing s with
  | nil => simp
  | cons x xs ih => simp [rsOutList, ih]

theorem rs_phase_apply {q m : Nat} (e : ReachableSliceEncoder q m) (s : e.State)
    (l : List (Fin q × Fin q)) :
    e.phase (rsApply e s l) = e.phase s + l.length := by
  induction l generalizing s with
  | nil => simp [rsApply]
  | cons x xs ih =>
      simp [rsApply, e.phase_step, ih]
      omega

/-- Exact-one operational collision property for a reachable-slice state. -/
def RSExactOneD {q m : Nat} (e : ReachableSliceEncoder q m) (D : Nat) (s : e.State) : Prop :=
  ∀ x y : Fin q × Fin q, x ≠ y → ∀ ta tb : List (Fin q × Fin q),
    ta.length = D → tb.length = D →
    ∃! i : Fin m, rsOutList e s i (x :: ta) = rsOutList e s i (y :: tb)

/-- Output-symbol surjectivity at a reachable-slice state. -/
def RSSurjOutAt {q m : Nat} (e : ReachableSliceEncoder q m) (s : e.State) : Prop :=
  ∀ i : Fin m, ∀ d : Fin q, ∃ x : Fin q × Fin q, e.out i s x = d

/-- Saturation at every reachable-slice state. -/
def RSSaturatedD {q m : Nat} (e : ReachableSliceEncoder q m) (D : Nat) : Prop :=
  ∀ s : e.State, RSSurjOutAt e s ∧ RSExactOneD e D s

private theorem rs_prefix_of_full {e : ReachableSliceEncoder q m} (s : e.State)
    (x y : Fin q × Fin q) (tail tail' : List (Fin q × Fin q))
    (hstate : rsApply e s (x :: tail) = rsApply e s (y :: tail'))
    {i : Fin m} {f g : List (Fin q × Fin q)}
    (htlen : tail.length = tail'.length) (hfg : f.length = g.length)
    (hfull : rsOutList e s i (x :: (tail ++ f)) = rsOutList e s i (y :: (tail' ++ g))) :
    rsOutList e s i (x :: tail) = rsOutList e s i (y :: tail') ∧
      rsOutList e (rsApply e s (x :: tail)) i f =
        rsOutList e (rsApply e s (y :: tail')) i g := by
  have hfull' : rsOutList e s i (x :: tail) ++
        rsOutList e (rsApply e s (x :: tail)) i f =
      rsOutList e s i (y :: tail') ++
        rsOutList e (rsApply e s (y :: tail')) i g := by
    rw [← rsOutList_append, ← rsOutList_append]
    exact hfull
  have hlen : (rsOutList e s i (x :: tail)).length =
      (rsOutList e s i (y :: tail')).length := by
    simp [rsOutList_length, htlen]
  exact List.append_inj hfull' hlen

private theorem rs_full_of_prefix_same {e : ReachableSliceEncoder q m} (s : e.State)
    (x y : Fin q × Fin q) (tail tail' f : List (Fin q × Fin q))
    (hstate : rsApply e s (x :: tail) = rsApply e s (y :: tail'))
    {i : Fin m}
    (hi : rsOutList e s i (x :: tail) = rsOutList e s i (y :: tail')) :
    rsOutList e s i (x :: (tail ++ f)) = rsOutList e s i (y :: (tail' ++ f)) := by
  calc
    rsOutList e s i (x :: (tail ++ f))
        = rsOutList e s i ((x :: tail) ++ f) := rfl
    _ = rsOutList e s i (x :: tail) ++
          rsOutList e (rsApply e s (x :: tail)) i f := rsOutList_append e s i (x :: tail) f
    _ = rsOutList e s i (y :: tail') ++
          rsOutList e (rsApply e s (y :: tail')) i f := by rw [hi, hstate]
    _ = rsOutList e s i ((y :: tail') ++ f) := (rsOutList_append e s i (y :: tail') f).symm
    _ = rsOutList e s i (y :: (tail' ++ f)) := rfl

/-- Operational pair-decoder semantics: for a fixed state and horizon D, all
two-stream output-word pairs distinguish differing first source symbols. -/
def PairDecodableD (e : ReachableSliceEncoder q m) (D : Nat) (s : e.State)
    (i j : Fin m) : Prop :=
  ∀ x y : Fin q × Fin q, ∀ ta tb : List (Fin q × Fin q),
    ta.length = D → tb.length = D →
    rsOutList e s i (x :: ta) = rsOutList e s i (y :: tb) →
    rsOutList e s j (x :: ta) = rsOutList e s j (y :: tb) → x = y

/-- Operational pair decoding implies at most one stream can collide on a
window whose first source symbols differ. -/
theorem pair_decodable_at_most_one {e : ReachableSliceEncoder q m} {D : Nat}
    {s : e.State} (hdec : ∀ i j : Fin m, i ≠ j → PairDecodableD e D s i j)
    {x y : Fin q × Fin q} (hxy : x ≠ y) (ta tb : List (Fin q × Fin q))
    (hta : ta.length = D) (htb : tb.length = D)
    {i j : Fin m} (hij : i ≠ j)
    (hi : rsOutList e s i (x :: ta) = rsOutList e s i (y :: tb))
    (hj : rsOutList e s j (x :: ta) = rsOutList e s j (y :: tb)) : False :=
  hxy (hdec i j hij x y ta tb hta htb hi hj)

theorem rs_hist_injection_aux {e : ReachableSliceEncoder q m} {D : Nat} (hq : 2 ≤ q)
    (hs : RSSaturatedD e D) : ∀ (l : Nat), l ≤ D → ∀ (s : e.State)
    (h h' : List (Fin q × Fin q)),
      h.length = l → h'.length = l →
      rsApply e s h = rsApply e s h' → h = h' := by
  intro l
  induction l with
  | zero =>
      intro _ s h h' hh hh' _
      have h0 : h = [] := List.eq_nil_of_length_eq_zero hh
      have h0' : h' = [] := List.eq_nil_of_length_eq_zero hh'
      rw [h0, h0']
  | succ n ih =>
      intro hn s h h' hh hh' hstate
      cases h with
      | nil => simp at hh
      | cons x tail =>
          cases h' with
          | nil => simp at hh'
          | cons y tail' =>
              simp only [List.length_cons, Nat.succ_eq_add_one] at hh hh'
              have htail_len : tail.length = n := by omega
              have htail'_len : tail'.length = n := by omega
              have hstate_cons : rsApply e (e.step s x) tail =
                  rsApply e (e.step s y) tail' := by
                simpa [rsApply] using hstate
              by_cases hxy : x = y
              · subst hxy
                have htail_eq := ih (by omega) (e.step s x) tail tail'
                  htail_len htail'_len hstate_cons
                subst htail_eq
                simp
              · exfalso
                let k : Nat := D - n
                have hkpos : 0 < k := by dsimp [k]; omega
                let P : Fin m → Prop := fun i =>
                  rsOutList e s i (x :: tail) = rsOutList e s i (y :: tail')
                have hstate_x : rsApply e s (x :: tail) =
                    rsApply e s (y :: tail') := by
                  simpa [rsApply] using hstate
                let f0 : List (Fin q × Fin q) := x :: List.replicate (k - 1) x
                have hf0len : f0.length = k := by
                  dsimp [f0]; simp [List.length_replicate]; omega
                have hta0 : (tail ++ f0).length = D := by
                  simp [List.length_append, htail_len, hf0len]; dsimp [k]; omega
                have htb0 : (tail' ++ f0).length = D := by
                  simp [List.length_append, htail'_len, hf0len]; dsimp [k]; omega
                have hone0 := (hs s).2 x y hxy (tail ++ f0) (tail' ++ f0) hta0 htb0
                rcases hone0 with ⟨j0, hj0_full, huniq0⟩
                have hj0 : P j0 := (rs_prefix_of_full s x y tail tail' hstate_x (by omega : tail.length = tail'.length) (by simp [f0]) hj0_full).1
                have hP_unique : ∀ i : Fin m, P i → i = j0 := by
                  intro i hi
                  have hfull_i : rsOutList e s i (x :: (tail ++ f0)) =
                      rsOutList e s i (y :: (tail' ++ f0)) :=
                    rs_full_of_prefix_same s x y tail tail' f0 hstate_x hi
                  exact huniq0 i hfull_i
                -- any f,f' of length k: stream j0's suffix outputs agree
                have hconst : ∀ f f' : List (Fin q × Fin q),
                    f.length = k → f'.length = k →
                    rsOutList e (rsApply e s (x :: tail)) j0 f =
                      rsOutList e (rsApply e s (x :: tail)) j0 f' := by
                  intro f f' hf hf'
                  have hta : (tail ++ f).length = D := by
                    simp [List.length_append, htail_len, hf]; dsimp [k]; omega
                  have htb : (tail' ++ f').length = D := by
                    simp [List.length_append, htail'_len, hf']; dsimp [k]; omega
                  have hone := (hs s).2 x y hxy (tail ++ f) (tail' ++ f') hta htb
                  rcases hone with ⟨i, hfull_i, huniq⟩
                  have hpair := rs_prefix_of_full s x y tail tail' hstate_x (by omega : tail.length = tail'.length) (by omega : f.length = f'.length) hfull_i
                  have hi : P i := hpair.1
                  have hi_eq_j0 : i = j0 := hP_unique i hi
                  have hconf := hpair.2
                  rw [hi_eq_j0] at hconf
                  rw [← hstate_x] at hconf
                  exact hconf
                -- contradiction via output surjectivity at merged state
                let sf : e.State := rsApply e s (x :: tail)
                let c : Fin q := e.out j0 sf x
                obtain ⟨d, hdc⟩ := exists_fin_ne hq c
                obtain ⟨xd, hxd⟩ := (hs sf).1 j0 d
                let f : List (Fin q × Fin q) := xd :: List.replicate (k - 1) x
                have hflen : f.length = k := by dsimp [f]; simp [List.length_replicate]; omega
                have hconstf := hconst f f0 hflen hf0len
                have heq' : (e.out j0 sf xd ::
                      rsOutList e (e.step sf xd) j0 (List.replicate (k - 1) x)) =
                    (e.out j0 sf x ::
                      rsOutList e (e.step sf x) j0 (List.replicate (k - 1) x)) := by
                  simpa [f, f0, sf, rsOutList] using hconstf
                injection heq' with hhead _
                have hdc' : d = c := by
                  rw [← hxd]
                  exact hhead
                exact hdc hdc'


theorem reachableSlice_memory_lower_bound {q m D : Nat} (hq : 2 ≤ q)
    (e : ReachableSliceEncoder q m) (hs : RSSaturatedD e D) :
    q ^ (2 * D) ≤ @Fintype.card {s : e.State // e.phase s = D} (e.finite_slice D) := by
  classical
  letI : Fintype {s : e.State // e.phase s = D} := e.finite_slice D
  let f : (Fin D → Fin q × Fin q) → {s : e.State // e.phase s = D} :=
    fun h => ⟨rsApply e e.init (List.ofFn h), by
      rw [rs_phase_apply, e.phase_init, List.length_ofFn]
      simp⟩
  have hinj : Function.Injective f := by
    intro h h' hEq
    have hval : rsApply e e.init (List.ofFn h) =
        rsApply e e.init (List.ofFn h') := congrArg Subtype.val hEq
    have hlen : (List.ofFn h).length = D := List.length_ofFn
    have hlen' : (List.ofFn h').length = D := List.length_ofFn
    have hlist := rs_hist_injection_aux (e := e) (D := D) hq hs D le_rfl
      e.init (List.ofFn h) (List.ofFn h') hlen hlen' hval
    exact List.ofFn_inj.mp hlist
  have hle := Fintype.card_le_of_injective f hinj
  have hcard : Fintype.card (Fin D → Fin q × Fin q) = q ^ (2 * D) := by
    simp [Fintype.card_fun, Fintype.card_prod]
    have hq2 : q * q = q ^ 2 := by ring
    rw [hq2, pow_mul]
  simpa [hcard] using hle


/-- Binary D=0 streams a, b, a⊕b on F_2^2 give a concrete saturated
reachable-slice instance, showing the new lower-bound hypotheses are
inhabited rather than vacuous. -/
def z2 : Fin 2 := ⟨0, by decide⟩
def o2 : Fin 2 := ⟨1, by decide⟩

def unitOut (i : Fin 3) (x : Fin 2 × Fin 2) : Fin 2 :=
  if i.val = 0 then x.1
  else if i.val = 1 then x.2
  else if x.1 = x.2 then z2 else o2

lemma unitOut_surj : ∀ i : Fin 3, ∀ d : Fin 2, ∃ x : Fin 2 × Fin 2, unitOut i x = d := by
  decide

lemma unitOut_exists (x y : Fin 2 × Fin 2) (hxy : x ≠ y) :
    ∃ i : Fin 3, unitOut i x = unitOut i y := by
  revert x y
  decide

lemma unitOut_unique (x y : Fin 2 × Fin 2) (hxy : x ≠ y) :
    ∀ i j : Fin 3, unitOut i x = unitOut i y →
      unitOut j x = unitOut j y → i = j := by
  revert x y
  decide

lemma unitOut_exact (x y : Fin 2 × Fin 2) (hxy : x ≠ y) :
    ∃! i : Fin 3, unitOut i x = unitOut i y := by
  rcases unitOut_exists x y hxy with ⟨i, hi⟩
  exact ⟨i, hi, fun j hj => unitOut_unique x y hxy j i hj hi⟩

noncomputable def unitSaturatedEncoder : ReachableSliceEncoder 2 3 where
  State := Nat × Fin 1
  phase := fun s => s.1
  init := (0, ⟨0, by decide⟩)
  phase_init := rfl
  step := fun s _ => (s.1 + 1, s.2)
  phase_step := by intro s x; rfl
  out := fun i _ x => unitOut i x
  finite_slice := by
    intro t
    let e : {s : Nat × Fin 1 // s.1 = t} ≃ Fin 1 :=
      { toFun := fun s => s.1.2
        invFun := fun b => ⟨(t, b), rfl⟩
        left_inv := by
          intro s
          rcases s with ⟨⟨n, b⟩, h⟩
          subst h
          rfl
        right_inv := by intro b; rfl }
    exact Fintype.ofEquiv (Fin 1) e.symm

theorem unitSaturatedEncoder_saturated : RSSaturatedD unitSaturatedEncoder 0 := by
  intro s
  constructor
  · intro i d
    simpa [unitSaturatedEncoder, unitOut] using unitOut_surj i d
  · intro x y hxy ta tb hta htb
    have hta0 : ta = [] := List.length_eq_zero_iff.mp hta
    have htb0 : tb = [] := List.length_eq_zero_iff.mp htb
    subst hta0
    subst htb0
    have h := unitOut_exact x y hxy
    simpa [rsOutList, unitSaturatedEncoder, unitOut] using h


/-- Lift any fixed operational encoder to the reachable-slice model by adding a
local phase coordinate.  Each phase slice is a finite copy of `enc.State`, so
the lifted model is inhabited whenever `enc` is, and is no longer subject to
the impossible global finite-state phase-monotonicity obstruction. -/
noncomputable def phaseLift {q m : Nat} (enc : CausalEncoder q m) :
    ReachableSliceEncoder q m where
  State := Nat × enc.State
  phase := fun s => s.1
  init := (0, enc.init)
  phase_init := rfl
  step := fun s x => (s.1 + 1, enc.step s.2 x)
  phase_step := by intro s x; rfl
  out := fun i s x => enc.out i s.2 x
  finite_slice := by
    intro t
    let e : {s : Nat × enc.State // s.1 = t} ≃ enc.State :=
      { toFun := fun s => s.1.2
        invFun := fun a => ⟨(t, a), rfl⟩
        left_inv := by
          intro s
          rcases s with ⟨⟨n, a⟩, h⟩
          subst h
          rfl
        right_inv := by intro a; rfl }
    exact Fintype.ofEquiv enc.State e.symm

theorem phaseLift_apply {q m : Nat} (enc : CausalEncoder q m) (n : Nat)
    (s : enc.State) (l : List (Fin q × Fin q)) :
    rsApply (phaseLift enc) (n, s) l = (n + l.length, applyList enc s l) := by
  induction l generalizing n s with
  | nil => rfl
  | cons x xs ih =>
      change rsApply (phaseLift enc) (n + 1, enc.step s x) xs =
        (n + (xs.length + 1), applyList enc (enc.step s x) xs)
      rw [ih (n + 1) (enc.step s x)]
      congr 1
      omega

theorem phaseLift_outList {q m : Nat} (enc : CausalEncoder q m) (n : Nat)
    (s : enc.State) (i : Fin m) (l : List (Fin q × Fin q)) :
    rsOutList (phaseLift enc) (n, s) i l = outList enc s i l := by
  induction l generalizing n s with
  | nil => rfl
  | cons x xs ih =>
      change enc.out i s x :: rsOutList (phaseLift enc) (n + 1, enc.step s x) i xs =
        enc.out i s x :: outList enc (enc.step s x) i xs
      rw [ih (n + 1) (enc.step s x)]

theorem phaseLift_saturated {q m D : Nat} (enc : CausalEncoder q m)
    (hs : SaturatedD enc D) : RSSaturatedD (phaseLift enc) D := by
  intro s
  rcases s with ⟨n, a⟩
  constructor
  · intro i d
    exact (hs a).1 i d
  · intro x y hxy ta tb hta htb
    have h := (hs a).2 x y hxy ta tb hta htb
    simpa only [phaseLift_outList] using h

/-- A genuine nonvacuous D=1 saturated reachable-slice instance: lift the
Round-25 finite-field projective operational encoder over F_2. -/
noncomputable def binaryD1ProjectiveSlice:
    ReachableSliceEncoder (Q (ZMod 2)) (Fintype.card (Stream (ZMod 2) 1)) :=
  phaseLift (projectiveEncoder (F := ZMod 2) 1)

theorem binaryD1ProjectiveSlice_saturated :
    RSSaturatedD binaryD1ProjectiveSlice 1 := by
  apply phaseLift_saturated
  have hq : 2 ≤ Q (ZMod 2) := field_card_two_le (F := ZMod 2)
  have hd := projective_decodes (F := ZMod 2) 1
  have hm := stream_card (F := ZMod 2) 1
  exact saturation_of_stream_equality hq hd hm

theorem binaryD1ProjectiveSlice_memory_bound :
    (Q (ZMod 2)) ^ (2 * 1) ≤
      @Fintype.card {s : binaryD1ProjectiveSlice.State //
        binaryD1ProjectiveSlice.phase s = 1} (binaryD1ProjectiveSlice.finite_slice 1) := by
  have hq : 2 ≤ Q (ZMod 2) := field_card_two_le (F := ZMod 2)
  exact reachableSlice_memory_lower_bound hq binaryD1ProjectiveSlice
    binaryD1ProjectiveSlice_saturated

end CausalTimeVaryingRemediation
end Round26
end NecessaryOrganizationMathlib
