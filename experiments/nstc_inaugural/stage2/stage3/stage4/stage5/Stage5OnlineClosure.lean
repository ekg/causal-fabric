import Mathlib

set_option maxRecDepth 20000
set_option maxHeartbeats 4000000

/-! # Stage-5 online closure: partial-delivery iff theorem, closure safety, capped insufficiency, prefix no-go -/

namespace NecessarySpacetime
namespace Stage5

/-- Maximal elements of a finite visible set under a causal relation. -/
def maximalElements {α : Type*} (S : Finset α) (R : α → α → Prop) [DecidableRel R] : Finset α :=
  S.filter (fun x => ¬ ∃ y ∈ S, R x y)

/-- For finite strict causal orders, every element has a maximal element above it. -/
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
  have hmS : m ∈ S := by
    have := Finset.mem_filter.mp hmT
    exact this.1
  have hmrel : m = x ∨ R x m := by
    have := Finset.mem_filter.mp hmT
    exact this.2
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

/-- General partial-delivery theorem on finite strict causal orders: recovered maximal set
(from exact-past records of delivered origins D) equals the reference maximal set iff every
reference maximal origin is delivered. -/
theorem recovered_eq_reference_maximal_iff
    {α : Type*} [DecidableEq α] (S D : Finset α) (R : α → α → Prop) [DecidableRel R]
    (hDS : D ⊆ S) (htrans : ∀ a b c, R a b → R b c → R a c) (hirr : ∀ x, ¬ R x x) :
    maximalElements D R = maximalElements S R ↔ maximalElements S R ⊆ D := by
  classical
  constructor
  · intro heq
    rw [← heq]
    intro x hx
    exact (Finset.mem_filter.mp hx).1
  · intro hC
    ext x
    constructor
    · intro hxD
      have hxS : x ∈ S := hDS (Finset.mem_filter.mp hxD).1
      have hxmaxD : ¬ ∃ y ∈ D, R x y := (Finset.mem_filter.mp hxD).2
      refine Finset.mem_filter.mpr ⟨hxS, ?_⟩
      rintro ⟨y, hyS, hxy⟩
      rcases exists_maximal_above S R htrans hirr y hyS with ⟨m, hmS, hym, hmMax⟩
      have hxm : R x m := by
        rcases hym with rfl | h
        · exact hxy
        · exact htrans x y m hxy h
      have hmC : m ∈ maximalElements S R := by
        refine Finset.mem_filter.mpr ⟨hmS, ?_⟩
        rintro ⟨z, hzS, hmz⟩
        exact hmMax z hzS hmz
      have hmD : m ∈ D := hC hmC
      exact hxmaxD ⟨m, hmD, hxm⟩
    · intro hxSmax
      have hD : x ∈ D := hC hxSmax
      have hno : ¬ ∃ y ∈ D, R x y := by
        rintro ⟨y, hyD, hxy⟩
        have := (Finset.mem_filter.mp hxSmax).2
        exact this ⟨y, hDS hyD, hxy⟩
      exact Finset.mem_filter.mpr ⟨hD, hno⟩

/-- Closure criterion under process-chain assumptions: S eligible events, F producer final
origins, every eligible event is at/below its producer final; D delivered exact-past records;
stop condition all finals occur among delivered origins or delivered caused pasts. -/
def deliveredCausalPast {α : Type*} (S D : Finset α) (R : α → α → Prop) [DecidableRel R] : Finset α :=
  S.filter (fun x => ∃ y ∈ D, R x y)

def closureRecovered {α : Type*} [DecidableEq α] (F D : Finset α) (R : α → α → Prop) [DecidableRel R] : Finset α :=
  F.filter (fun f => f ∈ D ∧ ¬ ∃ y ∈ D, R f y)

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
    have hstopm := hstop m hmF
    have hmD : m ∈ D := by
      rcases hstopm with h | h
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
    have hstopx := hstop x hxF
    have hxD : x ∈ D := by
      rcases hstopx with h | h
      · exact h
      · rcases h with ⟨y, hyD, hxy⟩
        exact False.elim (hxmax y (hDsub hyD) hxy)
    have hnotdom : ¬ ∃ y ∈ D, R x y := by
      rintro ⟨y, hyD, hxy⟩
      exact hxmax y (hDsub hyD) hxy
    exact Finset.mem_filter.mpr ⟨hxF, hxD, hnotdom⟩

/-- Capped equality alone is insufficient: with three concurrent maxima and only two
delivered, both capped counts are 2 while the recovered maximal set misses the third origin. -/
theorem capped_equality_insufficient :
    let S : Finset Nat := {0, 1, 2}
    let D : Finset Nat := {0, 1}
    let R : Nat → Nat → Prop := fun _ _ => False
    maximalElements D R ≠ maximalElements S R ∧
    min 2 (maximalElements D R).card = min 2 (maximalElements S R).card := by
  classical
  let S : Finset Nat := {0, 1, 2}
  let D : Finset Nat := {0, 1}
  let R : Nat → Nat → Prop := fun _ _ => False
  have h1 : maximalElements D R = D := by ext x; simp [maximalElements, R]
  have h2 : maximalElements S R = S := by ext x; simp [maximalElements, R]
  constructor
  · rw [h1, h2]
    intro h
    have h2S : (2 : Nat) ∈ S := by simp [S]
    have h2D : (2 : Nat) ∈ D := by rw [h]; exact h2S
    simp [D] at h2D
  · rw [h1, h2]
    decide

/-- Deterministic prefix no-go: identical record-only observer prefix state with distinct
required reference outputs defeats any deterministic observer satisfying both executions. -/
theorem record_only_prefix_no_go
    {T O : Type*} (sA sB : T) (oA oB : O)
    (hs : sA = sB) (hdiff : oA ≠ oB) :
    ¬ ∃ f : T → O, f sA = oA ∧ f sB = oB := by
  intro h
  rcases h with ⟨f, hA, hB⟩
  apply hdiff
  rw [← hA, ← hB, hs]

theorem record_only_no_go_witness :
    ¬ ∃ f : Nat → Nat, f 0 = 2 ∧ f 0 = 1 :=
  record_only_prefix_no_go 0 0 2 1 rfl (by decide)

end Stage5
end NecessarySpacetime

#print axioms NecessarySpacetime.Stage5.exists_maximal_above
#print axioms NecessarySpacetime.Stage5.recovered_eq_reference_maximal_iff
#print axioms NecessarySpacetime.Stage5.closure_rule_safety
#print axioms NecessarySpacetime.Stage5.capped_equality_insufficient
#print axioms NecessarySpacetime.Stage5.record_only_prefix_no_go
