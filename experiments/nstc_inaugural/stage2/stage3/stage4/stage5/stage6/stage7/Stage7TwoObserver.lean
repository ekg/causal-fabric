import Mathlib

set_option maxRecDepth 20000
set_option maxHeartbeats 4000000

/-! # Stage-7 two-observer S0 characterization, fair-forwarding agreement, and different-prefix safety -/

namespace NecessarySpacetime
namespace Stage7

def maximalElements {α : Type*} (S : Finset α) (R : α → α → Prop) [DecidableRel R] : Finset α :=
  S.filter (fun x => ¬ ∃ y ∈ S, R x y)

lemma exists_maximal_above
    {α : Type*} [DecidableEq α] (S : Finset α) (R : α → α → Prop) [DecidableRel R]
    (htrans : ∀ a b c, R a b → R b c → R a c) (hirr : ∀ x, ¬ R x x) :
    ∀ x ∈ S, ∃ m ∈ S, (x = m ∨ R x m) ∧ ∀ y ∈ S, ¬ R m y := by
  classical
  intro x hx
  let U : α → Finset α := fun m => S.filter (fun y => y = m ∨ R m y)
  let T : Finset α := S.filter (fun m => m = x ∨ R x m)
  have hTne : T.Nonempty := by
    refine ⟨x, ?_⟩
    simp [T, hx]
  let N := S.card + 1
  obtain ⟨m, hmT, hmax⟩ := Finset.exists_max_image T (fun m => N - (U m).card) hTne
  have hmS : m ∈ S := (Finset.mem_filter.mp hmT).1
  have hmrel : m = x ∨ R x m := (Finset.mem_filter.mp hmT).2
  refine ⟨m, hmS, ?_, ?_⟩
  · rcases hmrel with rfl | h
    · exact Or.inl rfl
    · exact Or.inr h
  · intro y hyS hmy
    have hyT : y ∈ T := by
      refine Finset.mem_filter.mpr ⟨hyS, ?_⟩
      rcases hmrel with h | h
      · subst h; exact Or.inr hmy
      · exact Or.inr (htrans x m y h hmy)
    have hUy_sub : U y ⊆ U m := by
      intro z hz
      rcases Finset.mem_filter.mp hz with ⟨hzS, hzrel⟩
      refine Finset.mem_filter.mpr ⟨hzS, ?_⟩
      rcases hzrel with rfl | hyz
      · exact Or.inr hmy
      · exact Or.inr (htrans m y z hmy hyz)
    have hmU : m ∈ U m := by simp [U, hmS]
    have hmUy : m ∉ U y := by
      intro h
      rcases Finset.mem_filter.mp h with ⟨_, hrel⟩
      rcases hrel with h | h
      · rw [h] at hmy; exact hirr y hmy
      · exact hirr m (htrans m y m hmy h)
    have hssub : U y ⊂ U m := Finset.ssubset_iff_subset_ne.mpr ⟨hUy_sub, by
      intro heq
      have hmUm : m ∈ U m := hmU
      have : m ∈ U y := by rw [← heq] at hmUm; exact hmUm
      exact hmUy this⟩
    have hlt : (U y).card < (U m).card := Finset.card_lt_card hssub
    have hle : (U y).card ≤ S.card := Finset.card_le_card (by intro z hz; exact (Finset.mem_filter.mp hz).1)
    have hle2 : (U m).card ≤ S.card := Finset.card_le_card (by intro z hz; exact (Finset.mem_filter.mp hz).1)
    have hN : N - (U y).card ≤ N - (U m).card := hmax y hyT
    omega

/-- Operational S0 on a partial evidence set: all reported finals occur in delivered
origins D or in the union P of their exact causal pasts (exports only F, D, R—not true maxima). -/
def S0 {α : Type*} (F D : Finset α) (R : α → α → Prop) [DecidableRel R] : Prop :=
  ∀ f ∈ F, f ∈ D ∨ ∃ d ∈ D, R f d

/-- Characterization theorem: S0 on partial evidence (with all roster reports present) holds
iff every true maximal event's own record is delivered. True maxima appear only here/in reference,
never in the operational S0 predicate. -/
theorem S0_iff_true_maxima_delivered
    {α : Type*} [DecidableEq α] (S F D : Finset α) (R : α → α → Prop) [DecidableRel R]
    (hFsub : F ⊆ S) (hDsub : D ⊆ S)
    (hchain : ∀ x ∈ S, ∃ f ∈ F, x = f ∨ R x f)
    (htrans : ∀ a b c, R a b → R b c → R a c) (hirr : ∀ x, ¬ R x x) :
    S0 F D R ↔ maximalElements S R ⊆ D := by
  classical
  constructor
  · intro hstop m hm
    have hmS : m ∈ S := (Finset.mem_filter.mp hm).1
    have hmax : ∀ y ∈ S, ¬ R m y := by
      intro y hyS hmy
      exact (Finset.mem_filter.mp hm).2 ⟨y, hyS, hmy⟩
    rcases hchain m hmS with ⟨f, hfF, hmf⟩
    rcases hmf with rfl | hmr
    · rcases hstop m hfF with hD | ⟨d, hdD, hmd⟩
      · exact hD
      · exact False.elim (hmax d (hDsub hdD) hmd)
    · exact False.elim (hmax f (hFsub hfF) hmr)
  · intro hmax f hfF
    have hfS : f ∈ S := hFsub hfF
    by_cases hfMax : f ∈ maximalElements S R
    · exact Or.inl (hmax hfMax)
    · have hnot : ¬ (∀ y ∈ S, ¬ R f y) := by
        intro hno
        exact hfMax (Finset.mem_filter.mpr ⟨hfS, by
          intro hz; rcases hz with ⟨y, hyS, hfy⟩; exact hno y hyS hfy⟩)
      push_neg at hnot
      rcases hnot with ⟨y, hyS, hfy⟩
      rcases exists_maximal_above S R htrans hirr y hyS with ⟨m, hmS, hym, hmMax⟩
      have hfm : R f m := by
        rcases hym with rfl | h
        · exact hfy
        · exact htrans f y m hfy h
      have hmC : m ∈ maximalElements S R := Finset.mem_filter.mpr ⟨hmS, by
        intro hz; rcases hz with ⟨z, hzS, hmz⟩; exact hmMax z hzS hmz⟩
      exact Or.inr ⟨m, hmax hmC, hfm⟩

/-- Reports-present wrapper matching the operational S0 prerequisite: S0 holds on evidence
with all reports delivered iff evidence contains all reports and every true maximal record. -/
theorem S0_with_reports_characterization
    {α : Type*} [DecidableEq α] (S F D : Finset α) (R : α → α → Prop) [DecidableRel R]
    (hFsub : F ⊆ S) (hDsub : D ⊆ S)
    (hchain : ∀ x ∈ S, ∃ f ∈ F, x = f ∨ R x f)
    (htrans : ∀ a b c, R a b → R b c → R a c) (hirr : ∀ x, ¬ R x x)
    (allReports : Prop) :
    (allReports ∧ S0 F D R) ↔ (allReports ∧ maximalElements S R ⊆ D) := by
  constructor
  · rintro ⟨hr, hs⟩; exact ⟨hr, (S0_iff_true_maxima_delivered S F D R hFsub hDsub hchain htrans hirr).mp hs⟩
  · rintro ⟨hr, hm⟩; exact ⟨hr, (S0_iff_true_maxima_delivered S F D R hFsub hDsub hchain htrans hirr).mpr hm⟩

/-- Stage-4/5 recovered set from delivered origins and exact pasts: origins in D not in any
delivered causal past. -/
def closureRecovered {α : Type*} [DecidableEq α] (F D : Finset α) (R : α → α → Prop) [DecidableRel R] : Finset α :=
  F.filter (fun f => f ∈ D ∧ ¬ ∃ y ∈ D, R f y)

/-- Safety from Stage-5 closure criterion (core copy). -/
theorem closure_rule_safety
    {α : Type*} [DecidableEq α] (S F D : Finset α) (R : α → α → Prop) [DecidableRel R]
    (hFsub : F ⊆ S) (hDsub : D ⊆ S)
    (hchain : ∀ x ∈ S, ∃ f ∈ F, x = f ∨ R x f)
    (htrans : ∀ a b c, R a b → R b c → R a c) (hirr : ∀ x, ¬ R x x)
    (hstop : ∀ f ∈ F, f ∈ D ∨ ∃ y ∈ D, R f y) :
    closureRecovered F D R = maximalElements S R := by
  classical
  ext x
  constructor
  · intro hx
    rcases Finset.mem_filter.mp hx with ⟨hxF, hxD, hxnotdom⟩
    refine Finset.mem_filter.mpr ⟨hFsub hxF, ?_⟩
    rintro ⟨y, hyS, hxy⟩
    rcases exists_maximal_above S R htrans hirr y hyS with ⟨m, hmS, hym, hmMax⟩
    have hxm : R x m := by
      rcases hym with rfl | h
      · exact hxy
      · exact htrans x y m hxy h
    have hmF : m ∈ F := by
      rcases hchain m hmS with ⟨g, hgF, hgm⟩
      rcases hgm with rfl | hmg
      · exact hgF
      · have hmMax' : ¬ ∃ z ∈ S, R m z := by
          intro hz; rcases hz with ⟨z, hzS, hmz⟩; exact hmMax z hzS hmz
        exact False.elim (hmMax' ⟨g, hFsub hgF, hmg⟩)
    have hmC : m ∈ maximalElements S R := Finset.mem_filter.mpr ⟨hmS, by
      intro hz; rcases hz with ⟨z, hzS, hmz⟩; exact hmMax z hzS hmz⟩
    have hmD : m ∈ D := by
      rcases hstop m hmF with h | h
      · exact h
      · rcases h with ⟨y, hyD, hmy⟩
        exact False.elim (hmMax y (hDsub hyD) hmy)
    exact hxnotdom ⟨m, hmD, hxm⟩
  · intro hx
    have hxS : x ∈ S := (Finset.mem_filter.mp hx).1
    have hxmax : ∀ y ∈ S, ¬ R x y := by
      intro y hyS hxy
      exact (Finset.mem_filter.mp hx).2 ⟨y, hyS, hxy⟩
    have hxF : x ∈ F := by
      rcases hchain x hxS with ⟨g, hgF, hxg⟩
      rcases hxg with rfl | hxg
      · exact hgF
      · exact False.elim (hxmax g (hFsub hgF) hxg)
    have hxD : x ∈ D := by
      rcases hstop x hxF with h | h
      · exact h
      · rcases h with ⟨y, hyD, hxy⟩
        exact False.elim (hxmax y (hDsub hyD) hxy)
    have hnotdom : ¬ ∃ y ∈ D, R x y := by
      rintro ⟨y, hyD, hxy⟩; exact hxmax y (hDsub hyD) hxy
    exact Finset.mem_filter.mpr ⟨hxF, hxD, hnotdom⟩

/-- Fair forwarding merged evidence is deduplicating union: both observers eventually hold
U = D_A ∪ D_B. Under fair forwarding, both eventually certify iff U contains all reports and
all true maximal records. -/
theorem fair_forwarding_both_certify_iff
    {α : Type*} [DecidableEq α] (S F D_A D_B : Finset α) (R : α → α → Prop) [DecidableRel R]
    (hFsub : F ⊆ S) (hDA : D_A ⊆ S) (hDB : D_B ⊆ S)
    (hchain : ∀ x ∈ S, ∃ f ∈ F, x = f ∨ R x f)
    (htrans : ∀ a b c, R a b → R b c → R a c) (hirr : ∀ x, ¬ R x x)
    (allReports : Prop) :
    (allReports ∧ S0 F (D_A ∪ D_B) R) ↔
      (allReports ∧ maximalElements S R ⊆ (D_A ∪ D_B)) := by
  classical
  have hDU : D_A ∪ D_B ⊆ S := by
    intro x hx; rcases Finset.mem_union.mp hx with h | h; exact hDA h; exact hDB h
  exact S0_with_reports_characterization S F (D_A ∪ D_B) R hFsub hDU hchain htrans hirr allReports

/-- Different-prefix certification agreement: any local or merged evidence set satisfying S0
certifies exactly the reference maximal set (and hence identical capped cardinality), even if
observers certify at different prefixes. -/
theorem different_prefix_certifications_agree
    {α : Type*} [DecidableEq α] (S F D_A D_B : Finset α) (R : α → α → Prop) [DecidableRel R]
    (hFsub : F ⊆ S) (hDA : D_A ⊆ S) (hDB : D_B ⊆ S)
    (hchain : ∀ x ∈ S, ∃ f ∈ F, x = f ∨ R x f)
    (htrans : ∀ a b c, R a b → R b c → R a c) (hirr : ∀ x, ¬ R x x)
    (hstopA : S0 F D_A R) (hstopB : S0 F D_B R) :
    closureRecovered F D_A R = maximalElements S R ∧
    closureRecovered F D_B R = maximalElements S R ∧
    min 2 (closureRecovered F D_A R).card = min 2 (closureRecovered F D_B R).card := by
  have hA : closureRecovered F D_A R = maximalElements S R :=
    closure_rule_safety S F D_A R hFsub hDA hchain htrans hirr hstopA
  have hB : closureRecovered F D_B R = maximalElements S R :=
    closure_rule_safety S F D_B R hFsub hDB hchain htrans hirr hstopB
  exact ⟨hA, hB, by rw [hA, hB]⟩

/-- Fair forwarding eventual both-certify + agreement composite: if the union contains all roster reports and all
true maximal records, merged S0 holds, both eventually certify on U, and all certified outputs
agree with the exact reference maximal set and capped value. -/
theorem fair_forwarding_eventually_both_certify_and_agree
    {α : Type*} [DecidableEq α] (S F D_A D_B : Finset α) (R : α → α → Prop) [DecidableRel R]
    (hFsub : F ⊆ S) (hDA : D_A ⊆ S) (hDB : D_B ⊆ S)
    (hchain : ∀ x ∈ S, ∃ f ∈ F, x = f ∨ R x f)
    (htrans : ∀ a b c, R a b → R b c → R a c) (hirr : ∀ x, ¬ R x x)
    (allReports : Prop) (hrep : allReports)
    (hmax : maximalElements S R ⊆ (D_A ∪ D_B)) :
    allReports ∧ S0 F (D_A ∪ D_B) R ∧
    closureRecovered F (D_A ∪ D_B) R = maximalElements S R ∧
    min 2 (closureRecovered F (D_A ∪ D_B) R).card =
      min 2 (maximalElements S R).card := by
  have hDU : D_A ∪ D_B ⊆ S := by
    intro x hx; rcases Finset.mem_union.mp hx with h | h; exact hDA h; exact hDB h
  have hstop : S0 F (D_A ∪ D_B) R :=
    (S0_iff_true_maxima_delivered S F (D_A ∪ D_B) R hFsub hDU hchain htrans hirr).mpr hmax
  have hsaf := closure_rule_safety S F (D_A ∪ D_B) R hFsub hDU hchain htrans hirr hstop
  exact ⟨hrep, hstop, hsaf, by rw [hsaf]⟩

end Stage7
end NecessarySpacetime

#print axioms NecessarySpacetime.Stage7.S0_iff_true_maxima_delivered
#print axioms NecessarySpacetime.Stage7.S0_with_reports_characterization
#print axioms NecessarySpacetime.Stage7.fair_forwarding_both_certify_iff
#print axioms NecessarySpacetime.Stage7.different_prefix_certifications_agree
#print axioms NecessarySpacetime.Stage7.fair_forwarding_eventually_both_certify_and_agree
