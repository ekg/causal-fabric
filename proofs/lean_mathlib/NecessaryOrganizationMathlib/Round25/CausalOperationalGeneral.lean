import NecessaryOrganizationMathlib.Round25.CausalOperational

/-!
# General-D operational memory lower bound from saturation

Using a state-transition operational encoder, exact-one collision for length
D+1 continuations with differing first source symbol, and output-symbol
surjectivity at each state (weaker than full uniformity), we prove by induction
on history length that every length-D source history from a fixed common past
maps injectively to encoder states.  Hence `q^(2D) <= |State|`.
-/

namespace NecessaryOrganizationMathlib
namespace Round25
namespace CausalOperationalGeneral

open NecessaryOrganizationMathlib.Round25.CausalOperational

universe u
variable {q m : Nat}

def applyList (enc : CausalEncoder q m) (s : enc.State) : List (Fin q × Fin q) → enc.State
  | [] => s
  | x :: xs => applyList enc (enc.step s x) xs

def outList (enc : CausalEncoder q m) (s : enc.State) (i : Fin m) :
    List (Fin q × Fin q) → List (Fin q)
  | [] => []
  | x :: xs => enc.out i s x :: outList enc (enc.step s x) i xs

@[simp] theorem applyList_nil (enc : CausalEncoder q m) (s : enc.State) :
    applyList enc s [] = s := rfl
@[simp] theorem applyList_cons (enc : CausalEncoder q m) (s : enc.State)
    (x : Fin q × Fin q) (xs : List (Fin q × Fin q)) :
    applyList enc s (x :: xs) = applyList enc (enc.step s x) xs := rfl
@[simp] theorem outList_nil (enc : CausalEncoder q m) (s : enc.State) (i : Fin m) :
    outList enc s i [] = [] := rfl
@[simp] theorem outList_cons (enc : CausalEncoder q m) (s : enc.State) (i : Fin m)
    (x : Fin q × Fin q) (xs : List (Fin q × Fin q)) :
    outList enc s i (x :: xs) = enc.out i s x :: outList enc (enc.step s x) i xs := rfl

theorem applyList_append (enc : CausalEncoder q m) (s : enc.State)
    (a b : List (Fin q × Fin q)) :
    applyList enc s (a ++ b) = applyList enc (applyList enc s a) b := by
  induction a generalizing s with
  | nil => simp
  | cons x xs ih => simp [applyList, ih]

theorem outList_append (enc : CausalEncoder q m) (s : enc.State) (i : Fin m)
    (a b : List (Fin q × Fin q)) :
    outList enc s i (a ++ b) = outList enc s i a ++ outList enc (applyList enc s a) i b := by
  induction a generalizing s with
  | nil => simp
  | cons x xs ih => simp [outList, applyList, ih]

theorem outList_length (enc : CausalEncoder q m) (s : enc.State) (i : Fin m) :
    ∀ l : List (Fin q × Fin q), (outList enc s i l).length = l.length := by
  intro l
  induction l generalizing s with
  | nil => simp
  | cons x xs ih => simp [outList, ih]

def ExactOneD (enc : CausalEncoder q m) (D : Nat) (s : enc.State) : Prop :=
  ∀ x y : Fin q × Fin q, x ≠ y → ∀ ta tb : List (Fin q × Fin q),
    ta.length = D → tb.length = D →
    ∃! i : Fin m, outList enc s i (x :: ta) = outList enc s i (y :: tb)

def SurjOutAt (enc : CausalEncoder q m) (s : enc.State) : Prop :=
  ∀ i : Fin m, ∀ d : Fin q, ∃ x : Fin q × Fin q, enc.out i s x = d

def SaturatedD (enc : CausalEncoder q m) (D : Nat) : Prop :=
  ∀ s : enc.State, SurjOutAt enc s ∧ ExactOneD enc D s

private theorem prefix_of_full {enc : CausalEncoder q m} (s : enc.State)
    (x y : Fin q × Fin q) (tail tail' : List (Fin q × Fin q))
    (hstate : applyList enc s (x :: tail) = applyList enc s (y :: tail'))
    {i : Fin m} {f g : List (Fin q × Fin q)}
    (htlen : tail.length = tail'.length) (hfg : f.length = g.length)
    (hfull : outList enc s i (x :: (tail ++ f)) = outList enc s i (y :: (tail' ++ g))) :
    outList enc s i (x :: tail) = outList enc s i (y :: tail') ∧
      outList enc (applyList enc s (x :: tail)) i f =
        outList enc (applyList enc s (y :: tail')) i g := by
  have hfull' : outList enc s i (x :: tail) ++
        outList enc (applyList enc s (x :: tail)) i f =
      outList enc s i (y :: tail') ++
        outList enc (applyList enc s (y :: tail')) i g := by
    rw [← outList_append, ← outList_append]
    exact hfull
  have hlen : (outList enc s i (x :: tail)).length =
      (outList enc s i (y :: tail')).length := by
    simp [outList_length, htlen]
  exact List.append_inj hfull' hlen

private theorem full_of_prefix_same {enc : CausalEncoder q m} (s : enc.State)
    (x y : Fin q × Fin q) (tail tail' f : List (Fin q × Fin q))
    (hstate : applyList enc s (x :: tail) = applyList enc s (y :: tail'))
    {i : Fin m}
    (hi : outList enc s i (x :: tail) = outList enc s i (y :: tail')) :
    outList enc s i (x :: (tail ++ f)) = outList enc s i (y :: (tail' ++ f)) := by
  calc
    outList enc s i (x :: (tail ++ f))
        = outList enc s i ((x :: tail) ++ f) := rfl
    _ = outList enc s i (x :: tail) ++
          outList enc (applyList enc s (x :: tail)) i f := outList_append enc s i (x :: tail) f
    _ = outList enc s i (y :: tail') ++
          outList enc (applyList enc s (y :: tail')) i f := by rw [hi, hstate]
    _ = outList enc s i ((y :: tail') ++ f) := (outList_append enc s i (y :: tail') f).symm
    _ = outList enc s i (y :: (tail' ++ f)) := rfl

/-- Operational pair-decoder semantics: for a fixed state and horizon D, all
two-stream output-word pairs distinguish differing first source symbols. -/
def PairDecodableD (enc : CausalEncoder q m) (D : Nat) (s : enc.State)
    (i j : Fin m) : Prop :=
  ∀ x y : Fin q × Fin q, ∀ ta tb : List (Fin q × Fin q),
    ta.length = D → tb.length = D →
    outList enc s i (x :: ta) = outList enc s i (y :: tb) →
    outList enc s j (x :: ta) = outList enc s j (y :: tb) → x = y

/-- Operational pair decoding implies at most one stream can collide on a
window whose first source symbols differ. -/
theorem pair_decodable_at_most_one {enc : CausalEncoder q m} {D : Nat}
    {s : enc.State} (hdec : ∀ i j : Fin m, i ≠ j → PairDecodableD enc D s i j)
    {x y : Fin q × Fin q} (hxy : x ≠ y) (ta tb : List (Fin q × Fin q))
    (hta : ta.length = D) (htb : tb.length = D)
    {i j : Fin m} (hij : i ≠ j)
    (hi : outList enc s i (x :: ta) = outList enc s i (y :: tb))
    (hj : outList enc s j (x :: ta) = outList enc s j (y :: tb)) : False :=
  hxy (hdec i j hij x y ta tb hta htb hi hj)

theorem hist_injection_aux {enc : CausalEncoder q m} {D : Nat} (hq : 2 ≤ q)
    (hs : SaturatedD enc D) : ∀ (l : Nat), l ≤ D → ∀ (s : enc.State)
    (h h' : List (Fin q × Fin q)),
      h.length = l → h'.length = l →
      applyList enc s h = applyList enc s h' → h = h' := by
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
              have hstate_cons : applyList enc (enc.step s x) tail =
                  applyList enc (enc.step s y) tail' := by
                simpa [applyList] using hstate
              by_cases hxy : x = y
              · subst hxy
                have htail_eq := ih (by omega) (enc.step s x) tail tail'
                  htail_len htail'_len hstate_cons
                subst htail_eq
                simp
              · exfalso
                let k : Nat := D - n
                have hkpos : 0 < k := by dsimp [k]; omega
                let P : Fin m → Prop := fun i =>
                  outList enc s i (x :: tail) = outList enc s i (y :: tail')
                have hstate_x : applyList enc s (x :: tail) =
                    applyList enc s (y :: tail') := by
                  simpa [applyList] using hstate
                let f0 : List (Fin q × Fin q) := x :: List.replicate (k - 1) x
                have hf0len : f0.length = k := by
                  dsimp [f0]; simp [List.length_replicate]; omega
                have hta0 : (tail ++ f0).length = D := by
                  simp [List.length_append, htail_len, hf0len]; dsimp [k]; omega
                have htb0 : (tail' ++ f0).length = D := by
                  simp [List.length_append, htail'_len, hf0len]; dsimp [k]; omega
                have hone0 := (hs s).2 x y hxy (tail ++ f0) (tail' ++ f0) hta0 htb0
                rcases hone0 with ⟨j0, hj0_full, huniq0⟩
                have hj0 : P j0 := (prefix_of_full s x y tail tail' hstate_x (by omega : tail.length = tail'.length) (by simp [f0]) hj0_full).1
                have hP_unique : ∀ i : Fin m, P i → i = j0 := by
                  intro i hi
                  have hfull_i : outList enc s i (x :: (tail ++ f0)) =
                      outList enc s i (y :: (tail' ++ f0)) :=
                    full_of_prefix_same s x y tail tail' f0 hstate_x hi
                  exact huniq0 i hfull_i
                -- any f,f' of length k: stream j0's suffix outputs agree
                have hconst : ∀ f f' : List (Fin q × Fin q),
                    f.length = k → f'.length = k →
                    outList enc (applyList enc s (x :: tail)) j0 f =
                      outList enc (applyList enc s (x :: tail)) j0 f' := by
                  intro f f' hf hf'
                  have hta : (tail ++ f).length = D := by
                    simp [List.length_append, htail_len, hf]; dsimp [k]; omega
                  have htb : (tail' ++ f').length = D := by
                    simp [List.length_append, htail'_len, hf']; dsimp [k]; omega
                  have hone := (hs s).2 x y hxy (tail ++ f) (tail' ++ f') hta htb
                  rcases hone with ⟨i, hfull_i, huniq⟩
                  have hpair := prefix_of_full s x y tail tail' hstate_x (by omega : tail.length = tail'.length) (by omega : f.length = f'.length) hfull_i
                  have hi : P i := hpair.1
                  have hi_eq_j0 : i = j0 := hP_unique i hi
                  have hconf := hpair.2
                  rw [hi_eq_j0] at hconf
                  rw [← hstate_x] at hconf
                  exact hconf
                -- contradiction via output surjectivity at merged state
                let sf : enc.State := applyList enc s (x :: tail)
                let c : Fin q := enc.out j0 sf x
                obtain ⟨d, hdc⟩ := exists_fin_ne hq c
                obtain ⟨xd, hxd⟩ := (hs sf).1 j0 d
                let f : List (Fin q × Fin q) := xd :: List.replicate (k - 1) x
                have hflen : f.length = k := by dsimp [f]; simp [List.length_replicate]; omega
                have hconstf := hconst f f0 hflen hf0len
                have heq' : (enc.out j0 sf xd ::
                      outList enc (enc.step sf xd) j0 (List.replicate (k - 1) x)) =
                    (enc.out j0 sf x ::
                      outList enc (enc.step sf x) j0 (List.replicate (k - 1) x)) := by
                  simpa [f, f0, sf, outList] using hconstf
                injection heq' with hhead _
                have hdc' : d = c := by
                  rw [← hxd]
                  exact hhead
                exact hdc hdc'

theorem memory_lower_bound_general {q m D : Nat} (hq : 2 ≤ q)
    (enc : CausalEncoder q m) (hs : SaturatedD enc D) :
    q ^ (2 * D) ≤ Fintype.card enc.State := by
  classical
  let f : (Fin D → Fin q × Fin q) → enc.State := fun h =>
    applyList enc enc.init (List.ofFn h)
  have hinj : Function.Injective f := by
    intro h h' hEq
    have hlen : (List.ofFn h).length = D := List.length_ofFn
    have hlen' : (List.ofFn h').length = D := List.length_ofFn
    have hlist := hist_injection_aux (enc := enc) (D := D) hq hs D le_rfl enc.init
      (List.ofFn h) (List.ofFn h') hlen hlen' hEq
    exact List.ofFn_inj.mp hlist
  have hle := Fintype.card_le_of_injective f hinj
  have hcard : Fintype.card (Fin D → Fin q × Fin q) = q ^ (2 * D) := by
    simp [Fintype.card_fun, Fintype.card_prod]
    have hq2 : q * q = q ^ 2 := by ring
    rw [hq2, pow_mul]
  simpa [hcard] using hle

end CausalOperationalGeneral
end Round25
end NecessaryOrganizationMathlib
