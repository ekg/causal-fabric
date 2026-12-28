import Mathlib

set_option maxRecDepth 20000
set_option maxHeartbeats 4000000

/-! # Stage 7: concrete roster-report evidence S0 characterization and fair-forwarding agreement -/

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
  have hTne : T.Nonempty := ⟨x, by simp [T, hx]⟩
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

/-- Concrete delivered evidence: record pairs (origin, exact past) and closure report pairs
(producer, final-or- none), plus known roster and its trusted final-or-empty report map. -/
structure Evidence where
  roster : Finset Nat
  reportFinal : Nat → Option Nat
  deliveredRecords : Finset (Nat × Finset Nat)
  deliveredReports : Finset (Nat × Option Nat)

def reportsPresent (E : Evidence) : Prop :=
  ∀ p ∈ E.roster, (p, E.reportFinal p) ∈ E.deliveredReports

def deliveredOrigin (E : Evidence) (o : Nat) : Prop :=
  ∃ past, (o, past) ∈ E.deliveredRecords

def deliveredPast (E : Evidence) (x : Nat) : Prop :=
  ∃ o past, (o, past) ∈ E.deliveredRecords ∧ x ∈ past

/-- Operational S0 on concrete evidence (all roster reports present; every delivered nonempty
reported final is a delivered origin or in a delivered exact past). -/
def S0Evidence (E : Evidence) : Prop :=
  reportsPresent E ∧
  ∀ p ∈ E.roster, ∀ f, (p, some f) ∈ E.deliveredReports →
    deliveredOrigin E f ∨ deliveredPast E f

noncomputable def certifiedSet (E : Evidence) (S : Finset Nat) : Finset Nat := by
  classical
  exact (S.filter (fun x => deliveredOrigin E x)) \ (S.filter (fun x => deliveredPast E x))

/-- Roster-report characterization on concrete evidence: S0Evidence holds iff every roster
report is present and every true maximal event's own record is delivered. -/
theorem S0Evidence_iff_reports_and_max_records
    (E : Evidence) (S : Finset Nat) (R : Nat → Nat → Prop) [DecidableRel R]
    (hRsub : ∀ o past, (o, past) ∈ E.deliveredRecords →
      o ∈ S ∧ ∀ x ∈ S, x ∈ past ↔ R x o)
    (hFinalSub : ∀ p ∈ E.roster, ∀ f, (p, some f) ∈ E.deliveredReports → f ∈ S)
    (hFinalChain : ∀ x ∈ S, ∃ p ∈ E.roster, ∃ f, E.reportFinal p = some f ∧ (x = f ∨ R x f))
    (htrans : ∀ a b c, R a b → R b c → R a c) (hirr : ∀ x, ¬ R x x) :
    S0Evidence E ↔
      reportsPresent E ∧ ∀ m ∈ maximalElements S R, deliveredOrigin E m := by
  classical
  constructor
  · intro hs
    refine ⟨hs.1, ?_⟩
    intro m hm
    have hmS : m ∈ S := (Finset.mem_filter.mp hm).1
    have hmax : ∀ y ∈ S, ¬ R m y := by
      intro y hy hmy; exact (Finset.mem_filter.mp hm).2 ⟨y, hy, hmy⟩
    rcases hFinalChain m hmS with ⟨p, hp, f, hpf, hmf⟩
    rcases hmf with rfl | hmr
    · have hrep : (p, some m) ∈ E.deliveredReports := by simpa [hpf] using hs.1 p hp
      rcases hs.2 p hp m hrep with hD | hP
      · exact hD
      · rcases hP with ⟨o, past, hrec, hmem⟩
        have := (hRsub o past hrec).2 m hmS
        exact False.elim (hmax o (hRsub o past hrec).1 (this.mp hmem))
    · exact False.elim (hmax f (hFinalSub p hp f (by simpa [hpf] using hs.1 p hp)) hmr)
  · rintro ⟨hrep, hmaxD⟩
    refine ⟨hrep, ?_⟩
    intro p hp f hmem
    have hfS : f ∈ S := hFinalSub p hp f hmem
    by_cases hfMax : f ∈ maximalElements S R
    · exact Or.inl (hmaxD f hfMax)
    · have hnot : ∃ y ∈ S, R f y := by
        by_contra hno
        push_neg at hno
        exact hfMax (Finset.mem_filter.mpr ⟨hfS, by
          intro hz; rcases hz with ⟨y, hy, hfy⟩; exact hno y hy hfy⟩)
      rcases hnot with ⟨y, hyS, hfy⟩
      rcases exists_maximal_above S R htrans hirr y hyS with ⟨m, hmS, hym, hmMax⟩
      have hfm : R f m := by
        rcases hym with rfl | h
        · exact hfy
        · exact htrans f y m hfy h
      have hmC : m ∈ maximalElements S R := Finset.mem_filter.mpr ⟨hmS, by
        intro hz; rcases hz with ⟨z, hzS, hmz⟩; exact hmMax z hzS hmz⟩
      rcases hmaxD m hmC with ⟨past, hrec⟩
      have hfPast : f ∈ past := ((hRsub m past hrec).2 f hfS).mpr hfm
      exact Or.inr ⟨m, past, hrec, hfPast⟩

/-- Safety from S0Evidence: certified D\P equals the true maximal set and capped outputs agree. -/
theorem certifiedSet_eq_maximal
    (E : Evidence) (S : Finset Nat) (R : Nat → Nat → Prop) [DecidableRel R]
    (hRsub : ∀ o past, (o, past) ∈ E.deliveredRecords →
      o ∈ S ∧ ∀ x ∈ S, x ∈ past ↔ R x o)
    (hFinalSub : ∀ p ∈ E.roster, ∀ f, (p, some f) ∈ E.deliveredReports → f ∈ S)
    (hFinalChain : ∀ x ∈ S, ∃ p ∈ E.roster, ∃ f, E.reportFinal p = some f ∧ (x = f ∨ R x f))
    (htrans : ∀ a b c, R a b → R b c → R a c) (hirr : ∀ x, ¬ R x x)
    (hS0 : S0Evidence E) :
    certifiedSet E S = maximalElements S R := by
  classical
  have hmaxD := (S0Evidence_iff_reports_and_max_records E S R hRsub hFinalSub hFinalChain htrans hirr).mp hS0 |>.2
  ext x
  constructor
  · intro hx
    rcases Finset.mem_sdiff.mp hx with ⟨hxD, hxNotP⟩
    rcases Finset.mem_filter.mp hxD with ⟨hxS, hxOrig⟩
    refine Finset.mem_filter.mpr ⟨hxS, ?_⟩
    rintro ⟨y, hyS, hxy⟩
    rcases exists_maximal_above S R htrans hirr y hyS with ⟨m, hmS, hym, hmMax⟩
    have hxm : R x m := by
      rcases hym with rfl | h
      · exact hxy
      · exact htrans x y m hxy h
    have hmC : m ∈ maximalElements S R := Finset.mem_filter.mpr ⟨hmS, by
      intro hz; rcases hz with ⟨z, hzS, hmz⟩; exact hmMax z hzS hmz⟩
    rcases hmaxD m hmC with ⟨past, hrec⟩
    have hxPast : x ∈ past := ((hRsub m past hrec).2 x hxS).mpr hxm
    exact hxNotP (Finset.mem_filter.mpr ⟨hxS, ⟨m, past, hrec, hxPast⟩⟩)
  · intro hx
    have hxS : x ∈ S := (Finset.mem_filter.mp hx).1
    have hxMax : ∀ y ∈ S, ¬ R x y := by
      intro y hy hxy; exact (Finset.mem_filter.mp hx).2 ⟨y, hy, hxy⟩
    have hxD : deliveredOrigin E x := hmaxD x hx
    have hxNotP : ¬ deliveredPast E x := by
      rintro ⟨o, past, hrec, hmem⟩
      have hoS : o ∈ S := (hRsub o past hrec).1
      have hxo : R x o := ((hRsub o past hrec).2 x hxS).mp hmem
      exact hxMax o hoS hxo
    exact Finset.mem_sdiff.mpr ⟨Finset.mem_filter.mpr ⟨hxS, hxD⟩, by
      intro hmem; exact hxNotP (Finset.mem_filter.mp hmem).2⟩

/-- Deduplicating union of two observers' evidence with same roster/report map. -/
noncomputable def unionEvidence (EA EB : Evidence) : Evidence :=
  { roster := EA.roster,
    reportFinal := EA.reportFinal,
    deliveredRecords := EA.deliveredRecords ∪ EB.deliveredRecords,
    deliveredReports := EA.deliveredReports ∪ EB.deliveredReports }

theorem deliveredOrigin_union (EA EB : Evidence) (o : Nat) :
    deliveredOrigin (unionEvidence EA EB) o ↔ deliveredOrigin EA o ∨ deliveredOrigin EB o := by
  constructor
  · rintro ⟨past, hmem⟩
    simp only [unionEvidence, Finset.mem_union] at hmem
    rcases hmem with h | h
    · exact Or.inl ⟨past, h⟩
    · exact Or.inr ⟨past, h⟩
  · rintro (⟨past, hmem⟩ | ⟨past, hmem⟩)
    · exact ⟨past, by simp [unionEvidence, hmem]⟩
    · exact ⟨past, by simp [unionEvidence, hmem]⟩

theorem deliveredPast_union (EA EB : Evidence) (x : Nat) :
    deliveredPast (unionEvidence EA EB) x ↔ deliveredPast EA x ∨ deliveredPast EB x := by
  constructor
  · rintro ⟨o, past, hmem, hx⟩
    simp only [unionEvidence, Finset.mem_union] at hmem
    rcases hmem with h | h
    · exact Or.inl ⟨o, past, h, hx⟩
    · exact Or.inr ⟨o, past, h, hx⟩
  · rintro (⟨o, past, hmem, hx⟩ | ⟨o, past, hmem, hx⟩)
    · exact ⟨o, past, by simp [unionEvidence, hmem], hx⟩
    · exact ⟨o, past, by simp [unionEvidence, hmem], hx⟩

theorem reportsPresent_union_iff (EA EB : Evidence) :
    reportsPresent (unionEvidence EA EB) ↔
      ∀ p ∈ EA.roster, (p, EA.reportFinal p) ∈ EA.deliveredReports ∪ EB.deliveredReports := by
  simp [reportsPresent, unionEvidence]

/-- Static union characterization: S0Evidence on deduplicated union iff all roster reports
present and all true maximal records delivered to the union. -/
theorem union_S0Evidence_iff (EA EB : Evidence) (S : Finset Nat) (R : Nat → Nat → Prop)
    [DecidableRel R]
    (hEA : ∀ o past, (o, past) ∈ EA.deliveredRecords → o ∈ S ∧ ∀ x ∈ S, x ∈ past ↔ R x o)
    (hEB : ∀ o past, (o, past) ∈ EB.deliveredRecords → o ∈ S ∧ ∀ x ∈ S, x ∈ past ↔ R x o)
    (hFinalSub : ∀ p ∈ EA.roster, ∀ f, (p, some f) ∈ (unionEvidence EA EB).deliveredReports → f ∈ S)
    (hFinalChain : ∀ x ∈ S, ∃ p ∈ EA.roster, ∃ f, EA.reportFinal p = some f ∧ (x = f ∨ R x f))
    (htrans : ∀ a b c, R a b → R b c → R a c) (hirr : ∀ x, ¬ R x x) :
    S0Evidence (unionEvidence EA EB) ↔
      reportsPresent (unionEvidence EA EB) ∧
      ∀ m ∈ maximalElements S R, deliveredOrigin (unionEvidence EA EB) m := by
  have hRsub : ∀ o past, (o, past) ∈ (unionEvidence EA EB).deliveredRecords →
      o ∈ S ∧ ∀ x ∈ S, x ∈ past ↔ R x o := by
    intro o past hmem
    simp only [unionEvidence, Finset.mem_union] at hmem
    rcases hmem with h | h
    · exact hEA o past h
    · exact hEB o past h
  exact S0Evidence_iff_reports_and_max_records (unionEvidence EA EB) S R hRsub hFinalSub hFinalChain htrans hirr

/-- Fair forwarding stream: an infinite sequence of two-observer evidence states eventually
both equal the deduplicated union U and continues in that state (forwarding does not stop on
local certification). Contains a genuine ∃N eventual quantifier. -/
def FairForwarding (stream : Nat → Evidence × Evidence) (U : Evidence) : Prop :=
  ∃ N, ∀ n ≥ N, stream n = (U, U)

/-- Precise eventual both-certify condition under fair forwarding: if union U has all roster
reports and contains every true maximal record, then both observers eventually hold U and
certify every state from N onward with exact reference/capped outputs; conversely if S0Evidence U
holds, the condition reportsPresent U ∧ maxima⊆deliveredOrigin U holds. -/
theorem fair_forwarding_eventually_both_certify_and_agree
    (U : Evidence) (S : Finset Nat) (R : Nat → Nat → Prop) [DecidableRel R]
    (hRsub : ∀ o past, (o, past) ∈ U.deliveredRecords →
      o ∈ S ∧ ∀ x ∈ S, x ∈ past ↔ R x o)
    (hFinalSub : ∀ p ∈ U.roster, ∀ f, (p, some f) ∈ U.deliveredReports → f ∈ S)
    (hFinalChain : ∀ x ∈ S, ∃ p ∈ U.roster, ∃ f, U.reportFinal p = some f ∧ (x = f ∨ R x f))
    (htrans : ∀ a b c, R a b → R b c → R a c) (hirr : ∀ x, ¬ R x x)
    (hrepU : reportsPresent U)
    (hmaxU : ∀ m ∈ maximalElements S R, deliveredOrigin U m)
    (stream : Nat → Evidence × Evidence) (hfair : FairForwarding stream U) :
    ∃ N, (∀ n ≥ N, S0Evidence (stream n).1 ∧ S0Evidence (stream n).2) ∧
      certifiedSet (stream N).1 S = maximalElements S R ∧
      certifiedSet (stream N).2 S = maximalElements S R ∧
      min 2 (certifiedSet (stream N).1 S).card = min 2 (certifiedSet (stream N).2 S).card := by
  classical
  rcases hfair with ⟨N, hN⟩
  have hS0U : S0Evidence U :=
    (S0Evidence_iff_reports_and_max_records U S R hRsub hFinalSub hFinalChain htrans hirr).mpr
      ⟨hrepU, hmaxU⟩
  have hcertU := certifiedSet_eq_maximal U S R hRsub hFinalSub hFinalChain htrans hirr hS0U
  refine ⟨N, ?_⟩
  constructor
  · intro n hn
    have hnU : stream n = (U, U) := hN n hn
    rw [hnU]
    exact ⟨hS0U, hS0U⟩
  · have hNstream : stream N = (U, U) := hN N (le_refl N)
    rw [hNstream, hcertU]
    exact ⟨rfl, rfl, rfl⟩

/-- Different-prefix certification agreement: any two concrete evidence sets satisfying S0
(not necessarily same prefix/set) certify the same exact maximal set and capped value. -/
theorem different_prefix_evidence_agree
    (E₁ E₂ : Evidence) (S : Finset Nat) (R : Nat → Nat → Prop) [DecidableRel R]
    (hRsub₁ : ∀ o past, (o, past) ∈ E₁.deliveredRecords →
      o ∈ S ∧ ∀ x ∈ S, x ∈ past ↔ R x o)
    (hRsub₂ : ∀ o past, (o, past) ∈ E₂.deliveredRecords →
      o ∈ S ∧ ∀ x ∈ S, x ∈ past ↔ R x o)
    (hFinalSub₁ : ∀ p ∈ E₁.roster, ∀ f, (p, some f) ∈ E₁.deliveredReports → f ∈ S)
    (hFinalSub₂ : ∀ p ∈ E₂.roster, ∀ f, (p, some f) ∈ E₂.deliveredReports → f ∈ S)
    (hFinalChain₁ : ∀ x ∈ S, ∃ p ∈ E₁.roster, ∃ f, E₁.reportFinal p = some f ∧ (x = f ∨ R x f))
    (hFinalChain₂ : ∀ x ∈ S, ∃ p ∈ E₂.roster, ∃ f, E₂.reportFinal p = some f ∧ (x = f ∨ R x f))
    (htrans : ∀ a b c, R a b → R b c → R a c) (hirr : ∀ x, ¬ R x x)
    (hS0₁ : S0Evidence E₁) (hS0₂ : S0Evidence E₂) :
    certifiedSet E₁ S = maximalElements S R ∧
    certifiedSet E₂ S = maximalElements S R ∧
    min 2 (certifiedSet E₁ S).card = min 2 (certifiedSet E₂ S).card := by
  have h1 := certifiedSet_eq_maximal E₁ S R hRsub₁ hFinalSub₁ hFinalChain₁ htrans hirr hS0₁
  have h2 := certifiedSet_eq_maximal E₂ S R hRsub₂ hFinalSub₂ hFinalChain₂ htrans hirr hS0₂
  exact ⟨h1, h2, by rw [h1, h2]⟩

end Stage7
end NecessarySpacetime

#print axioms NecessarySpacetime.Stage7.S0Evidence_iff_reports_and_max_records
#print axioms NecessarySpacetime.Stage7.certifiedSet_eq_maximal
#print axioms NecessarySpacetime.Stage7.union_S0Evidence_iff
#print axioms NecessarySpacetime.Stage7.fair_forwarding_eventually_both_certify_and_agree
#print axioms NecessarySpacetime.Stage7.different_prefix_evidence_agree
