import Mathlib

/-!
# Round-26 exact prefix collision double-counting theorem

Under exact-one full-window collision, nesting of prefix and full agreement,
and conditional per-stream continuation uniformity (each already-agreeing
stream matches on exactly `q^k` of the `q^(2k)` continuation pairs), double
counting gives exactly `q^k` streams agreeing on a source prefix of length
`r = D+1-k`.  This is the exact-hypothesis form of the candidate prefix law;
projective grids are checked in the exact laboratory.
-/

namespace NecessaryOrganizationMathlib
namespace Round26
namespace CausalPrefixDesigns

universe u

theorem prefix_count_law {S C : Type} [Fintype S] [Fintype C] [DecidableEq S]
    (agree : S → Prop) [DecidablePred agree]
    (full : S → C → Prop) [DecidableRel full]
    {m k : Nat}
    (hOnly : ∀ s c, full s c → agree s)
    (hExact : ∀ c, ∃! s, full s c)
    (hPer : ∀ s, agree s → (Finset.univ.filter (fun c => full s c)).card = m)
    (hTotal : Fintype.card C = m * k) (hm : 0 < m) :
    (Finset.univ.filter agree).card = k := by
  classical
  have hsum1 : ∑ s : S, (Finset.univ.filter (fun c => full s c)).card = Fintype.card C := by
    have hcard : ∑ s : S, (Finset.univ.filter (fun c => full s c)).card =
        Fintype.card (Sigma (fun s : S => {c : C // full s c})) := by
      rw [Fintype.card_sigma]
      apply Finset.sum_congr rfl
      intro s _
      rw [← Fintype.card_subtype (fun c : C => full s c)]
    rw [hcard]
    apply Fintype.card_congr
    refine
      { toFun := fun p => p.2.1
        invFun := fun c =>
          let s := (hExact c).choose
          ⟨s, ⟨c, (hExact c).choose_spec.1⟩⟩
        left_inv := by
          rintro ⟨s, ⟨c, hc⟩⟩
          have hs : (hExact c).choose = s := ((hExact c).choose_spec.2 s hc).symm
          subst hs
          rfl
        right_inv := by intro c; rfl }
  have hsum2 : ∑ s : S, (Finset.univ.filter (fun c => full s c)).card =
      ∑ s : S, (if agree s then m else 0) := by
    apply Finset.sum_congr rfl
    intro s _
    by_cases hs : agree s
    · rw [if_pos hs]; exact hPer s hs
    · rw [if_neg hs]
      have hempty : (Finset.univ.filter (fun c => full s c)) = ∅ := by
        apply Finset.eq_empty_iff_forall_notMem.mpr
        intro c hc
        exact hs (hOnly s c (Finset.mem_filter.mp hc).2)
      simp [hempty]
  have hsum3 : ∑ s : S, (if agree s then m else 0) =
      (Finset.univ.filter agree).card * m := by
    rw [← Finset.sum_filter]
    simp [Finset.sum_const]
  have hmul : (Finset.univ.filter agree).card * m = k * m := by
    calc
      (Finset.univ.filter agree).card * m = Fintype.card C := by
        rw [← hsum3, ← hsum2, hsum1]
      _ = m * k := hTotal
      _ = k * m := Nat.mul_comm m k
  exact Nat.eq_of_mul_eq_mul_right hm hmul

/-- Corollary with q-ary continuation counts: for `k=D+1-r`, `q^k` agreeing
streams correspond to `q^(2k)` continuation pairs with `q^k` matches per
agreeing stream under exact-one collision and conditional suffix uniformity. -/
theorem prefix_collision_law {S C : Type} [Fintype S] [Fintype C] [DecidableEq S]
    (agree : S → Prop) [DecidablePred agree]
    (full : S → C → Prop) [DecidableRel full]
    {q k : Nat} (hq : 1 < q)
    (hOnly : ∀ s c, full s c → agree s)
    (hExact : ∀ c, ∃! s, full s c)
    (hPer : ∀ s, agree s → (Finset.univ.filter (fun c => full s c)).card = q ^ k)
    (hTotal : Fintype.card C = q ^ (2 * k)) :
    (Finset.univ.filter agree).card = q ^ k := by
  have hm : 0 < q ^ k := by positivity
  have hTotal' : Fintype.card C = q ^ k * q ^ k := by
    rw [hTotal, ← pow_add]; congr 1; omega
  exact prefix_count_law agree full hOnly hExact hPer hTotal' hm

end CausalPrefixDesigns
end Round26
end NecessaryOrganizationMathlib
