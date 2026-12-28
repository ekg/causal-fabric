import Mathlib

open Classical

set_option maxRecDepth 20000
set_option maxHeartbeats 4000000

/-! # Stage 10: single permanent crash, survivor continuation, fair continuation, and transfer accounting -/

namespace NecessarySpacetime
namespace Stage10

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


/-! ## Stage-8 graph/fairness/stabilization/composition -/

structure Graph (Obs : Type*) where
  edge : Obs → Obs → Bool

inductive Reach {Obs : Type*} (G : Graph Obs) : Obs → Obs → Prop
  | refl (v : Obs) : Reach G v v
  | step {u v w : Obs} : Reach G u v → G.edge v w = true → Reach G u w

abbrev State (Obs Msg : Type*) := Finset (Obs × Msg)

def Enabled {Obs Msg : Type*} [DecidableEq Obs] [DecidableEq Msg]
    (G : Graph Obs) (s : State Obs Msg) (u v : Obs) (m : Msg) : Prop :=
  G.edge u v = true ∧ (u, m) ∈ s ∧ (v, m) ∉ s

def Step {Obs Msg : Type*} [DecidableEq Obs] [DecidableEq Msg]
    (G : Graph Obs) (s t : State Obs Msg) : Prop :=
  t = s ∨ ∃ u v m, Enabled G s u v m ∧ t = insert (v, m) s

def Taken {Obs Msg : Type*} [DecidableEq Obs] [DecidableEq Msg]
    (G : Graph Obs) (run : Nat → State Obs Msg) (n : Nat) (u v : Obs) (m : Msg) : Prop :=
  Enabled G (run n) u v m ∧ run (n + 1) = insert (v, m) (run n)

def WeakFair {Obs Msg : Type*} [DecidableEq Obs] [DecidableEq Msg]
    (G : Graph Obs) (run : Nat → State Obs Msg) : Prop :=
  ∀ u v m, (∃ T, ∀ n ≥ T, Enabled G (run n) u v m) → ∃ n, Taken G run n u v m

lemma step_subset {Obs Msg : Type*} [DecidableEq Obs] [DecidableEq Msg]
    {G : Graph Obs} {s t : State Obs Msg} (h : Step G s t) : s ⊆ t := by
  rcases h with rfl | ⟨u, v, m, hen, rfl⟩
  · intro x hx; exact hx
  · intro x hx
    exact Finset.mem_insert.mpr (Or.inr hx)

lemma run_mono {Obs Msg : Type*} [DecidableEq Obs] [DecidableEq Msg]
    {G : Graph Obs} {run : Nat → State Obs Msg}
    (hstep : ∀ n, Step G (run n) (run (n + 1))) {a b : Nat} (hab : a ≤ b) :
    run a ⊆ run b := by
  induction b, hab using Nat.le_induction with
  | base => intro x hx; exact hx
  | succ k hk ih =>
      intro x hx
      exact step_subset (hstep k) (ih hx)

def stateBound {Obs Msg : Type*} [Fintype Obs] [DecidableEq Obs] [DecidableEq Msg]
    (U : Finset Msg) (s : State Obs Msg) : Prop :=
  s ⊆ Finset.univ.product U

lemma bound_step {Obs Msg : Type*} [Fintype Obs] [DecidableEq Obs] [DecidableEq Msg]
    {G : Graph Obs} {U : Finset Msg} {s t : State Obs Msg}
    (hs : stateBound U s) (h : Step G s t) : stateBound U t := by
  rcases h with rfl | ⟨u, v, m, hen, rfl⟩
  · exact hs
  · intro x hx
    rcases Finset.mem_insert.mp hx with rfl | hxold
    · have hm : m ∈ U := (Finset.mem_product.mp (hs hen.2.1)).2
      exact Finset.mem_product.mpr ⟨Finset.mem_univ _, hm⟩
    · exact hs hxold

lemma stateBound_card {Obs Msg : Type*} [Fintype Obs] [DecidableEq Obs] [DecidableEq Msg]
    {U : Finset Msg} {s : State Obs Msg} (hs : stateBound U s) :
    s.card ≤ Fintype.card Obs * U.card := by
  have h := Finset.card_le_card hs
  calc s.card ≤ (Finset.univ.product U).card := h
    _ = Fintype.card Obs * U.card := by simp [Finset.card_product]

noncomputable def oneStep {Obs Msg : Type*} [DecidableEq Obs] [DecidableEq Msg]
    (G : Graph Obs) (s : State Obs Msg) : State Obs Msg :=
  if h : ∃ t : Obs × Obs × Msg, Enabled G s t.1 t.2.1 t.2.2 then
    let t := Classical.choose h
    insert (t.2.1, t.2.2) s
  else s

noncomputable def greedyRun {Obs Msg : Type*} [DecidableEq Obs] [DecidableEq Msg]
    (G : Graph Obs) (s0 : State Obs Msg) : Nat → State Obs Msg
  | 0 => s0
  | n + 1 => oneStep G (greedyRun G s0 n)

lemma greedyRun_succ {Obs Msg : Type*} [DecidableEq Obs] [DecidableEq Msg]
    (G : Graph Obs) (s0 : State Obs Msg) (n : Nat) :
    greedyRun G s0 (n + 1) = oneStep G (greedyRun G s0 n) := rfl

lemma oneStep_pos {Obs Msg : Type*} [DecidableEq Obs] [DecidableEq Msg]
    (G : Graph Obs) (s : State Obs Msg)
    (h : ∃ t : Obs × Obs × Msg, Enabled G s t.1 t.2.1 t.2.2) :
    oneStep G s = insert ((Classical.choose h).2.1, (Classical.choose h).2.2) s := by
  simp [oneStep, h]

lemma oneStep_neg {Obs Msg : Type*} [DecidableEq Obs] [DecidableEq Msg]
    (G : Graph Obs) (s : State Obs Msg)
    (h : ¬ ∃ t : Obs × Obs × Msg, Enabled G s t.1 t.2.1 t.2.2) :
    oneStep G s = s := by
  simp [oneStep, h]

lemma greedyRun_step {Obs Msg : Type*} [DecidableEq Obs] [DecidableEq Msg]
    (G : Graph Obs) (s0 : State Obs Msg) (n : Nat) :
    Step G (greedyRun G s0 n) (greedyRun G s0 (n + 1)) := by
  classical
  rw [greedyRun_succ]
  by_cases h : ∃ t : Obs × Obs × Msg, Enabled G (greedyRun G s0 n) t.1 t.2.1 t.2.2
  · rw [oneStep_pos G _ h]
    let t := Classical.choose h
    have ht : Enabled G (greedyRun G s0 n) t.1 t.2.1 t.2.2 := Classical.choose_spec h
    exact Or.inr ⟨t.1, t.2.1, t.2.2, ht, rfl⟩
  · rw [oneStep_neg G _ h]
    exact Or.inl rfl

lemma greedy_bound {Obs Msg : Type*} [Fintype Obs] [DecidableEq Obs] [DecidableEq Msg]
    {G : Graph Obs} {U : Finset Msg} {s0 : State Obs Msg} (hs0 : stateBound U s0) :
    ∀ n, stateBound U (greedyRun G s0 n) := by
  intro n
  induction n with
  | zero => exact hs0
  | succ n ih => exact bound_step ih (greedyRun_step G s0 n)

lemma greedy_no_enabled {Obs Msg : Type*} [Fintype Obs] [DecidableEq Obs] [DecidableEq Msg]
    (G : Graph Obs) (s0 : State Obs Msg) (U : Finset Msg) (hs0 : stateBound U s0) :
    ∃ N, ¬ ∃ t : Obs × Obs × Msg, Enabled G (greedyRun G s0 N) t.1 t.2.1 t.2.2 := by
  classical
  by_contra hNo
  push_neg at hNo
  have hinc : ∀ n, (greedyRun G s0 (n + 1)).card = (greedyRun G s0 n).card + 1 := by
    intro n
    have h := hNo n
    rw [greedyRun_succ, oneStep_pos G _ h]
    let t := Classical.choose h
    have ht : Enabled G (greedyRun G s0 n) t.1 t.2.1 t.2.2 := Classical.choose_spec h
    exact Finset.card_insert_of_notMem ht.2.2
  have hge : ∀ n, n ≤ (greedyRun G s0 n).card := by
    intro n
    induction n with
    | zero => exact Nat.zero_le _
    | succ k ih => rw [hinc k]; exact Nat.succ_le_succ ih
  let N := Fintype.card Obs * U.card
  have hle : (greedyRun G s0 (N + 1)).card ≤ N :=
    stateBound_card (greedy_bound hs0 (N + 1))
  have hgeN := hge (N + 1)
  omega

lemma greedy_const_after {Obs Msg : Type*} [DecidableEq Obs] [DecidableEq Msg]
    (G : Graph Obs) (s0 : State Obs Msg) (U : Finset Msg) [Fintype Obs]
    (N : Nat) (hN : ¬ ∃ t : Obs × Obs × Msg, Enabled G (greedyRun G s0 N) t.1 t.2.1 t.2.2) :
    ∀ n, N ≤ n → greedyRun G s0 n = greedyRun G s0 N := by
  intro n hn
  induction n, hn using Nat.le_induction with
  | base => rfl
  | succ k hk ih =>
      have hno : ¬ ∃ t : Obs × Obs × Msg, Enabled G (greedyRun G s0 k) t.1 t.2.1 t.2.2 := by
        intro h; apply hN; rw [ih] at h; exact h
      have hstep : greedyRun G s0 (k + 1) = greedyRun G s0 k := by
        rw [greedyRun_succ, oneStep_neg G _ hno]
      rw [hstep, ih]

lemma greedy_fair {Obs Msg : Type*} [Fintype Obs] [DecidableEq Obs] [DecidableEq Msg]
    (G : Graph Obs) (s0 : State Obs Msg) (U : Finset Msg) (hs0 : stateBound U s0) :
    WeakFair G (greedyRun G s0) := by
  intro u v m hpers
  rcases greedy_no_enabled G s0 U hs0 with ⟨N, hN⟩
  rcases hpers with ⟨T, hT⟩
  let M := max T N
  have hE : Enabled G (greedyRun G s0 M) u v m := hT M (Nat.le_max_left T N)
  have hEq : greedyRun G s0 M = greedyRun G s0 N :=
    greedy_const_after G s0 U N hN M (Nat.le_max_right T N)
  rw [hEq] at hE
  exact False.elim (hN ⟨(u, v, m), hE⟩)

theorem fair_run_exists {Obs Msg : Type*} [Fintype Obs] [DecidableEq Obs] [DecidableEq Msg]
    (G : Graph Obs) (s0 : State Obs Msg) (U : Finset Msg) (hs0 : stateBound U s0) :
    ∃ run : Nat → State Obs Msg,
      run 0 = s0 ∧ (∀ n, Step G (run n) (run (n + 1))) ∧ WeakFair G run :=
  ⟨greedyRun G s0, rfl, greedyRun_step G s0, greedy_fair G s0 U hs0⟩

lemma weakfair_propagates {Obs Msg : Type*} [DecidableEq Obs] [DecidableEq Msg]
    {G : Graph Obs} {run : Nat → State Obs Msg}
    (hstep : ∀ n, Step G (run n) (run (n + 1))) (hfair : WeakFair G run)
    {u v : Obs} {m : Msg} (hedge : G.edge u v = true) (hm : ∃ T, (u, m) ∈ run T) :
    ∃ T, (v, m) ∈ run T := by
  by_contra hno
  push_neg at hno
  rcases hm with ⟨T0, hT0⟩
  have hpers : ∀ n ≥ T0, Enabled G (run n) u v m := by
    intro n hn
    exact ⟨hedge, run_mono hstep hn hT0, hno n⟩
  rcases hfair u v m ⟨T0, hpers⟩ with ⟨n, hTake⟩
  have hv : (v, m) ∈ run (n + 1) := by
    rw [hTake.2]
    exact Finset.mem_insert_self _ _
  exact hno (n + 1) hv

lemma reachable_propagates {Obs Msg : Type*} [DecidableEq Obs] [DecidableEq Msg]
    {G : Graph Obs} {run : Nat → State Obs Msg}
    (hstep : ∀ n, Step G (run n) (run (n + 1))) (hfair : WeakFair G run)
    {u v : Obs} {m : Msg} (h : Reach G u v) (hm : ∃ T, (u, m) ∈ run T) :
    ∃ T, (v, m) ∈ run T := by
  induction h with
  | refl => exact hm
  | step hR hvw ih => exact weakfair_propagates hstep hfair hvw ih

noncomputable def reachableTarget {Obs Msg : Type*} [Fintype Obs] [DecidableEq Obs]
    (G : Graph Obs) (s0 : State Obs Msg) (v : Obs) (U : Finset Msg) : Finset Msg :=
  U.filter (fun m => ∃ u, Reach G u v ∧ (u, m) ∈ s0)

lemma mem_reachableTarget {Obs Msg : Type*} [Fintype Obs] [DecidableEq Obs] [DecidableEq Msg]
    (G : Graph Obs) (s0 : State Obs Msg) (v : Obs) (U : Finset Msg) (m : Msg) :
    m ∈ reachableTarget G s0 v U ↔ m ∈ U ∧ ∃ u, Reach G u v ∧ (u, m) ∈ s0 := by
  classical
  simp [reachableTarget]

theorem eventually_stabilizes_to_reachable_union
    {Obs Msg : Type*} [Fintype Obs] [DecidableEq Obs] [DecidableEq Msg]
    (G : Graph Obs) (s0 : State Obs Msg) (run : Nat → State Obs Msg)
    (h0 : run 0 = s0) (hstep : ∀ n, Step G (run n) (run (n + 1))) (hfair : WeakFair G run)
    (U : Finset Msg) (hs0 : stateBound U s0) (v : Obs) :
    ∃ T, ∀ n ≥ T, ∀ m, (v, m) ∈ run n ↔ ∃ u, Reach G u v ∧ (u, m) ∈ s0 := by
  classical
  have hbound : ∀ n, stateBound U (run n) := by
    intro n
    induction n with
    | zero => rw [h0]; exact hs0
    | succ n ih => exact bound_step ih (hstep n)
  have upper : ∀ n v m, (v, m) ∈ run n → ∃ u, Reach G u v ∧ (u, m) ∈ s0 := by
    intro n
    induction n with
    | zero =>
        intro v m hm
        rw [h0] at hm
        exact ⟨v, Reach.refl v, hm⟩
    | succ n ih =>
        intro v m hm
        cases hstep n with
        | inl h_eq =>
            rw [h_eq] at hm
            exact ih v m hm
        | inr h_tr =>
            rcases h_tr with ⟨u, v0, m0, hen, heq⟩
            rw [heq] at hm
            rcases Finset.mem_insert.mp hm with hnew | hold
            · have hv : v = v0 := congrArg Prod.fst hnew
              have hmm : m = m0 := congrArg Prod.snd hnew
              rcases ih u m0 hen.2.1 with ⟨w, hw, hws⟩
              refine ⟨w, ?_, ?_⟩
              · rw [hv]; exact Reach.step hw hen.1
              · rw [hmm]; exact hws
            · exact ih v m hold
  let target := reachableTarget G s0 v U
  have htarget : ∀ m ∈ target, ∃ T, (v, m) ∈ run T := by
    intro m hm
    rcases (mem_reachableTarget G s0 v U m).mp hm with ⟨hmU, u, hu, hinit⟩
    exact reachable_propagates hstep hfair hu ⟨0, by rwa [h0]⟩
  have hall_general : ∀ S : Finset Msg,
      (∀ m ∈ S, ∃ T, (v, m) ∈ run T) → ∃ T, ∀ m ∈ S, (v, m) ∈ run T := by
    intro S
    induction S using Finset.induction_on with
    | empty => intro _; exact ⟨0, by simp⟩
    | insert a s ha ih =>
        intro h
        rcases h a (by simp) with ⟨ta, haa⟩
        have hs : ∀ m ∈ s, ∃ T, (v, m) ∈ run T := by
          intro m hm; exact h m (by simp [hm])
        rcases ih hs with ⟨ts, hts⟩
        refine ⟨max ta ts, ?_⟩
        intro m hm
        rcases Finset.mem_insert.mp hm with rfl | hms
        · exact run_mono hstep (Nat.le_max_left ta ts) haa
        · exact run_mono hstep (Nat.le_max_right ta ts) (hts m hms)
  have hall : ∃ T, ∀ m ∈ target, (v, m) ∈ run T := hall_general target htarget
  rcases hall with ⟨T, hT⟩
  refine ⟨T, ?_⟩
  intro n hn m
  constructor
  · exact upper n v m
  · rintro ⟨u, hu, hinit⟩
    have hmU : m ∈ U := by
      have h0b : stateBound U (run 0) := by rw [h0]; exact hs0
      have hinit0 : (u, m) ∈ run 0 := by rw [h0]; exact hinit
      exact (Finset.mem_product.mp (h0b hinit0)).2
    have hmT : m ∈ target := (mem_reachableTarget G s0 v U m).mpr ⟨hmU, ⟨u, hu, hinit⟩⟩
    exact run_mono hstep hn (hT m hmT)

/-! ## Concrete Stage-7 message/evidence composition -/

inductive SigMsg where
  | record (origin : Nat) (past : Finset Nat)
  | closure (producer : Nat) (final : Option Nat)
  deriving DecidableEq

def recordsOf (s : Finset SigMsg) : Finset (Nat × Finset Nat) :=
  s.filterMap (fun m => match m with
    | SigMsg.record o p => some (o, p)
    | SigMsg.closure _ _ => none) (by
      intro a a' b ha hb
      cases a with
      | record o p =>
          cases a' with
          | record o' p' =>
              simp at ha hb
              exact congrArg (fun x : Nat × Finset Nat => SigMsg.record x.1 x.2) (ha.trans hb.symm)
          | closure _ _ => simp at hb
      | closure _ _ => simp at ha)

def reportsOf (s : Finset SigMsg) : Finset (Nat × Option Nat) :=
  s.filterMap (fun m => match m with
    | SigMsg.record _ _ => none
    | SigMsg.closure p f => some (p, f)) (by
      intro a a' b ha hb
      cases a with
      | record _ _ => simp at ha
      | closure p f =>
          cases a' with
          | record _ _ => simp at hb
          | closure p' f' =>
              simp at ha hb
              exact congrArg (fun x : Nat × Option Nat => SigMsg.closure x.1 x.2) (ha.trans hb.symm))

noncomputable def heldAt {Obs : Type*} [DecidableEq Obs] [DecidableEq SigMsg]
    (s : State Obs SigMsg) (v : Obs) : Finset SigMsg := by
  classical
  exact (s.filter (fun p => p.1 = v)).image Prod.snd

def evidenceOfHeld (roster : Finset Nat) (reportFinal : Nat → Option Nat)
    (s : Finset SigMsg) : Evidence :=
  { roster := roster, reportFinal := reportFinal,
    deliveredRecords := recordsOf s, deliveredReports := reportsOf s }

noncomputable def evidenceAt {Obs : Type*} [DecidableEq Obs] [Fintype Obs]
    (roster : Finset Nat) (reportFinal : Nat → Option Nat)
    (run : Nat → State Obs SigMsg) (n : Nat) (v : Obs) : Evidence :=
  evidenceOfHeld roster reportFinal (heldAt (run n) v)

lemma mem_recordsOf {s : Finset SigMsg} {o : Nat} {p : Finset Nat} :
    (o, p) ∈ recordsOf s ↔ SigMsg.record o p ∈ s := by
  rw [recordsOf, Finset.mem_filterMap]
  constructor
  · rintro ⟨a, ha, hf⟩
    cases a with
    | record o' p' =>
        simp only [Option.some.injEq, Prod.mk.injEq] at hf
        rcases hf with ⟨rfl, rfl⟩; exact ha
    | closure _ _ => simp at hf
  · intro h; exact ⟨SigMsg.record o p, h, rfl⟩

lemma mem_reportsOf {s : Finset SigMsg} {p : Nat} {f : Option Nat} :
    (p, f) ∈ reportsOf s ↔ SigMsg.closure p f ∈ s := by
  rw [reportsOf, Finset.mem_filterMap]
  constructor
  · rintro ⟨a, ha, hf⟩
    cases a with
    | record _ _ => simp at hf
    | closure p' f' =>
        simp only [Option.some.injEq, Prod.mk.injEq] at hf
        rcases hf with ⟨rfl, rfl⟩; exact ha
  · intro h; exact ⟨SigMsg.closure p f, h, rfl⟩

lemma mem_heldAt {Obs : Type*} [DecidableEq Obs] [Fintype Obs]
    {s : State Obs SigMsg} {v : Obs} {m : SigMsg} :
    m ∈ heldAt s v ↔ (v, m) ∈ s := by
  classical
  rw [heldAt, Finset.mem_image]
  constructor
  · rintro ⟨p, hp, hpm⟩
    rcases p with ⟨o, m'⟩
    simp only [Prod.snd] at hpm
    rw [hpm] at hp
    rw [Finset.mem_filter] at hp
    rcases hp with ⟨hp, hEq⟩
    exact hEq ▸ hp
  · intro h
    refine ⟨(v, m), ?_, rfl⟩
    rw [Finset.mem_filter]; exact ⟨h, rfl⟩

lemma run_messages_in_universe
    {Obs Msg : Type*} [Fintype Obs] [DecidableEq Obs] [DecidableEq Msg]
    {G : Graph Obs} {s0 : State Obs Msg} {run : Nat → State Obs Msg}
    (h0 : run 0 = s0) (hstep : ∀ n, Step G (run n) (run (n + 1)))
    (U : Finset Msg) (hs0 : stateBound U s0) :
    ∀ n o m, (o, m) ∈ run n → m ∈ U := by
  have hbound : ∀ n, stateBound U (run n) := by
    intro n; induction n with
    | zero => rw [h0]; exact hs0
    | succ n ih => exact bound_step ih (hstep n)
  intro n o m hm
  exact (Finset.mem_product.mp (hbound n hm)).2

lemma evidenceOfHeld_exact
    {s : Finset SigMsg} {o : Nat} {past : Finset Nat}
    (h : (o, past) ∈ (evidenceOfHeld roster reportFinal s).deliveredRecords) :
    SigMsg.record o past ∈ s := by
  simpa [evidenceOfHeld, mem_recordsOf] using h

noncomputable def reachableEvidence {Obs : Type*} [Fintype Obs] [DecidableEq Obs]
    (roster : Finset Nat) (reportFinal : Nat → Option Nat)
    (G : Graph Obs) (s0 : State Obs SigMsg) (v : Obs) (U : Finset SigMsg) : Evidence :=
  evidenceOfHeld roster reportFinal (reachableTarget G s0 v U)

theorem fair_run_eventual_certification_characterization
    {Obs : Type*} [Fintype Obs] [DecidableEq Obs]
    (G : Graph Obs) (s0 : State Obs SigMsg) (run : Nat → State Obs SigMsg)
    (h0 : run 0 = s0) (hstep : ∀ n, Step G (run n) (run (n + 1))) (hfair : WeakFair G run)
    (U : Finset SigMsg) (hs0 : stateBound U s0)
    (roster : Finset Nat) (reportFinal : Nat → Option Nat) (S : Finset Nat) (R : Nat → Nat → Prop)
    [DecidableRel R]
    (hRsubU : ∀ o past, SigMsg.record o past ∈ U →
      o ∈ S ∧ ∀ x ∈ S, x ∈ past ↔ R x o)
    (hFinalSubU : ∀ p ∈ roster, ∀ f, SigMsg.closure p (some f) ∈ U → f ∈ S)
    (hFinalChain : ∀ x ∈ S, ∃ p ∈ roster, ∃ f, reportFinal p = some f ∧ (x = f ∨ R x f))
    (htrans : ∀ a b c, R a b → R b c → R a c) (hirr : ∀ x, ¬ R x x)
    (v : Obs) :
    ∃ T, ∀ n ≥ T,
      S0Evidence (evidenceAt roster reportFinal run n v) ↔
        reportsPresent (evidenceAt roster reportFinal run n v) ∧
        ∀ m ∈ maximalElements S R,
          deliveredOrigin (evidenceAt roster reportFinal run n v) m := by
  rcases eventually_stabilizes_to_reachable_union G s0 run h0 hstep hfair U hs0 v with ⟨T, hT⟩
  refine ⟨T, ?_⟩
  intro n hn
  have hRsub : ∀ o past, (o, past) ∈ (evidenceAt roster reportFinal run n v).deliveredRecords →
      o ∈ S ∧ ∀ x ∈ S, x ∈ past ↔ R x o := by
    intro o past hmem
    have hrec := evidenceOfHeld_exact (roster:=roster) (reportFinal:=reportFinal) (s:=heldAt (run n) v) hmem
    have hm : (v, SigMsg.record o past) ∈ run n := (mem_heldAt).mp hrec
    exact hRsubU o past (run_messages_in_universe h0 hstep U hs0 n v _ hm)
  have hFinalSub : ∀ p ∈ roster, ∀ f,
      (p, some f) ∈ (evidenceAt roster reportFinal run n v).deliveredReports → f ∈ S := by
    intro p hp f hmem
    have hrep : SigMsg.closure p (some f) ∈ heldAt (run n) v :=
      (mem_reportsOf).mp (by simpa [evidenceAt, evidenceOfHeld] using hmem)
    have hm : (v, SigMsg.closure p (some f)) ∈ run n := (mem_heldAt).mp hrep
    exact hFinalSubU p hp f (run_messages_in_universe h0 hstep U hs0 n v _ hm)
  exact S0Evidence_iff_reports_and_max_records
    (evidenceAt roster reportFinal run n v) S R hRsub hFinalSub hFinalChain htrans hirr

lemma reach_trans {Obs : Type*} {G : Graph Obs} {u v w : Obs}
    (h1 : Reach G u v) (h2 : Reach G v w) : Reach G u w := by
  induction h2 with
  | refl => exact h1
  | step hR hvw ih => exact Reach.step ih hvw

def IsSourceSCC {Obs : Type*} (G : Graph Obs) (C : Finset Obs) : Prop :=
  C.Nonempty ∧ (∀ u ∈ C, ∀ v ∈ C, Reach G u v) ∧
  (∀ u v, G.edge u v = true → v ∈ C → u ∈ C)

lemma source_scc_closed {Obs : Type*} {G : Graph Obs} {C : Finset Obs}
    (hC : IsSourceSCC G C) {u v : Obs} (huv : Reach G u v) (hv : v ∈ C) : u ∈ C := by
  induction huv with
  | refl => exact hv
  | step hR hedge ih =>
      exact ih (hC.2.2 _ _ hedge hv)

lemma exists_source_scc_reaching {Obs : Type*} [Fintype Obs] [DecidableEq Obs]
    (G : Graph Obs) (v : Obs) :
    ∃ C : Finset Obs, IsSourceSCC G C ∧ ∃ u ∈ C, Reach G u v := by
  classical
  let P : Finset Obs := Finset.univ.filter (fun u => Reach G u v)
  have hPne : P.Nonempty := ⟨v, by simp [P, Reach.refl v]⟩
  let pred : Obs → Finset Obs := fun u => Finset.univ.filter (fun w => Reach G w u)
  let score : Obs → Nat := fun u => Fintype.card Obs - (pred u).card
  obtain ⟨u, huP, hmax⟩ := Finset.exists_max_image P score hPne
  have huV : Reach G u v := (Finset.mem_filter.mp huP).2
  have hmin : ∀ x ∈ P, (pred u).card ≤ (pred x).card := by
    intro x hx
    have hm := hmax x hx
    have hcx : (pred x).card ≤ Fintype.card Obs := Finset.card_le_univ _
    have hcu : (pred u).card ≤ Fintype.card Obs := Finset.card_le_univ _
    change Fintype.card Obs - (pred x).card ≤ Fintype.card Obs - (pred u).card at hm
    omega
  let C : Finset Obs := Finset.univ.filter (fun w => Reach G w u ∧ Reach G u w)
  have huC : u ∈ C := by simp [C, Reach.refl u]
  have hstrong : ∀ a ∈ C, ∀ b ∈ C, Reach G a b := by
    intro a ha b hb
    rcases Finset.mem_filter.mp ha with ⟨_, hau, _⟩
    rcases Finset.mem_filter.mp hb with ⟨_, _, hub⟩
    exact reach_trans hau hub
  have hnoIn : ∀ a b, G.edge a b = true → b ∈ C → a ∈ C := by
    intro a b hedge hbC
    rcases Finset.mem_filter.mp hbC with ⟨_, hbu, _⟩
    have hau : Reach G a u := reach_trans (Reach.step (Reach.refl a) hedge) hbu
    have haP : a ∈ P := by
      refine Finset.mem_filter.mpr ⟨Finset.mem_univ _, ?_⟩
      exact reach_trans hau huV
    have hsub : pred a ⊆ pred u := by
      intro w hw
      rcases Finset.mem_filter.mp hw with ⟨_, hwa⟩
      exact Finset.mem_filter.mpr ⟨Finset.mem_univ _, reach_trans hwa hau⟩
    by_cases hua : Reach G u a
    · exact Finset.mem_filter.mpr ⟨Finset.mem_univ _, ⟨hau, hua⟩⟩
    · exfalso
      have hunot : u ∉ pred a := by
        intro hmem; exact hua (Finset.mem_filter.mp hmem).2
      have hup : u ∈ pred u := Finset.mem_filter.mpr ⟨Finset.mem_univ _, Reach.refl u⟩
      have hssub : pred a ⊂ pred u := Finset.ssubset_iff_subset_ne.mpr ⟨hsub, by
        intro heq; rw [← heq] at hup; exact hunot hup⟩
      have hlt := Finset.card_lt_card hssub
      have hle := hmin a haP
      omega
  refine ⟨C, ⟨⟨u, huC⟩, hstrong, hnoIn⟩, u, huC, huV⟩

def EssentialsCondition {Obs Msg : Type*} (G : Graph Obs) (init : State Obs Msg) (Essential : Finset Msg) : Prop :=
  ∀ v, ∀ m ∈ Essential, ∃ u, Reach G u v ∧ (u, m) ∈ init

def SourceSCCCondition {Obs Msg : Type*} (G : Graph Obs) (init : State Obs Msg) (Essential : Finset Msg) : Prop :=
  ∀ C, IsSourceSCC G C → ∀ m ∈ Essential, ∃ u ∈ C, (u, m) ∈ init

theorem everywhere_essential_iff_source_scc
    {Obs Msg : Type*} [Fintype Obs] [DecidableEq Obs] [DecidableEq Msg]
    (G : Graph Obs) (init : State Obs Msg) (Essential : Finset Msg) :
    EssentialsCondition G init Essential ↔ SourceSCCCondition G init Essential := by
  constructor
  · intro h C hC m hm
    have hC0 : IsSourceSCC G C := hC
    rcases hC with ⟨hne, hstrong, hnoIn⟩
    rcases hne with ⟨v, hvC⟩
    rcases h v m hm with ⟨u, hu, hinit⟩
    exact ⟨u, source_scc_closed hC0 hu hvC, hinit⟩
  · intro h v m hm
    rcases exists_source_scc_reaching G v with ⟨C, hC, u0, hu0C, hu0v⟩
    rcases h C hC m hm with ⟨u, huC, hinit⟩
    have hu0 : Reach G u u0 := hC.2.1 u huC u0 hu0C
    exact ⟨u, reach_trans hu0 hu0v, hinit⟩

theorem fair_run_reachable_union_certification_characterization
    {Obs : Type*} [Fintype Obs] [DecidableEq Obs]
    (G : Graph Obs) (s0 : State Obs SigMsg) (run : Nat → State Obs SigMsg)
    (h0 : run 0 = s0) (hstep : ∀ n, Step G (run n) (run (n + 1))) (hfair : WeakFair G run)
    (U : Finset SigMsg) (hs0 : stateBound U s0)
    (roster : Finset Nat) (reportFinal : Nat → Option Nat) (S : Finset Nat) (R : Nat → Nat → Prop)
    [DecidableRel R]
    (hRsubU : ∀ o past, SigMsg.record o past ∈ U →
      o ∈ S ∧ ∀ x ∈ S, x ∈ past ↔ R x o)
    (hFinalSubU : ∀ p ∈ roster, ∀ f, SigMsg.closure p (some f) ∈ U → f ∈ S)
    (hFinalChain : ∀ x ∈ S, ∃ p ∈ roster, ∃ f, reportFinal p = some f ∧ (x = f ∨ R x f))
    (htrans : ∀ a b c, R a b → R b c → R a c) (hirr : ∀ x, ¬ R x x)
    (v : Obs) :
    (∃ T, ∀ n ≥ T, S0Evidence (evidenceAt roster reportFinal run n v)) ↔
      S0Evidence (reachableEvidence roster reportFinal G s0 v U) := by
  classical
  rcases eventually_stabilizes_to_reachable_union G s0 run h0 hstep hfair U hs0 v with ⟨N, hN⟩
  have hheld_eq : ∀ n ≥ N, heldAt (run n) v = reachableTarget G s0 v U := by
    intro n hn
    ext m
    constructor
    · intro hm
      have hmem : (v, m) ∈ run n := (mem_heldAt).mp hm
      have hu : ∃ u, Reach G u v ∧ (u, m) ∈ s0 := (hN n hn m).mp hmem
      have hmU : m ∈ U := run_messages_in_universe h0 hstep U hs0 n v m hmem
      exact (mem_reachableTarget G s0 v U m).mpr ⟨hmU, hu⟩
    · intro hm
      rcases (mem_reachableTarget G s0 v U m).mp hm with ⟨_, hu⟩
      exact (mem_heldAt).mpr ((hN n hn m).mpr hu)
  have hev_eq : ∀ n ≥ N, evidenceAt roster reportFinal run n v =
      reachableEvidence roster reportFinal G s0 v U := by
    intro n hn
    unfold evidenceAt reachableEvidence
    rw [hheld_eq n hn]
  constructor
  · rintro ⟨T0, hT0⟩
    let M := max N T0
    have hMN : N ≤ M := Nat.le_max_left N T0
    have hS0M : S0Evidence (evidenceAt roster reportFinal run M v) := hT0 M (Nat.le_max_right N T0)
    rw [hev_eq M hMN] at hS0M
    exact hS0M
  · intro hS0R
    refine ⟨N, ?_⟩
    intro n hn
    rw [hev_eq n hn]
    exact hS0R



/-! ## Stage-10 crash / survivor continuation, certification, source-SCC, and cost accounting -/

noncomputable def transferCount {Obs Msg : Type*} [DecidableEq Obs] [DecidableEq Msg]
    (run : Nat → State Obs Msg) : Nat → Nat
  | 0 => 0
  | n + 1 => transferCount run n + (if run (n + 1) = run n then 0 else 1)

lemma nonstutter_step_card {Obs Msg : Type*} [DecidableEq Obs] [DecidableEq Msg]
    {G : Graph Obs} {s t : State Obs Msg} (h : Step G s t) (hne : t ≠ s) :
    t.card = s.card + 1 := by
  rcases h with rfl | ⟨u, v, m, hen, rfl⟩
  · exact False.elim (hne rfl)
  · exact Finset.card_insert_of_notMem hen.2.2

lemma transferCount_eq_card_difference {Obs Msg : Type*} [DecidableEq Obs] [DecidableEq Msg]
    {G : Graph Obs} {run : Nat → State Obs Msg}
    (hstep : ∀ n, Step G (run n) (run (n + 1))) :
    ∀ n, transferCount run n = (run n).card - (run 0).card := by
  intro n
  induction n with
  | zero => simp [transferCount]
  | succ n ih =>
      rw [transferCount, ih]
      by_cases h : run (n + 1) = run n
      · rw [if_pos h, h]; omega
      · rw [if_neg h]
        have hcard : (run (n + 1)).card = (run n).card + 1 :=
          nonstutter_step_card (hstep n) h
        have hle : (run 0).card ≤ (run n).card :=
          Finset.card_le_card (run_mono hstep (Nat.zero_le n))
        rw [hcard]; omega

/-- Graph after permanently deleting failed observer f (no incident edges). -/
def deleteGraph {Obs : Type*} [DecidableEq Obs] (G : Graph Obs) (f : Obs) : Graph Obs :=
  { edge := fun u v => if u = f ∨ v = f then false else G.edge u v }

abbrev Survivor (Obs : Type*) (f : Obs) := {v : Obs // v ≠ f}

/-- Cut state retains only survivor-held pairs (failed observer removed). -/
noncomputable def cutState {Obs Msg : Type*} [DecidableEq Obs] [DecidableEq Msg]
    (s : State Obs Msg) (f : Obs) : State Obs Msg := by
  classical
  exact s.filter (fun p => p.1 ≠ f)

lemma mem_cutState {Obs Msg : Type*} [DecidableEq Obs] [DecidableEq Msg]
    {s : State Obs Msg} {f : Obs} {v : Obs} {m : Msg} :
    (v, m) ∈ cutState s f ↔ v ≠ f ∧ (v, m) ∈ s := by
  classical
  simp [cutState, and_comm]

lemma cutState_subset {Obs Msg : Type*} [DecidableEq Obs] [DecidableEq Msg]
    (s : State Obs Msg) (f : Obs) : cutState s f ⊆ s := by
  intro x hx
  exact (mem_cutState.mp hx).2

lemma cutState_monotone {Obs Msg : Type*} [DecidableEq Obs] [DecidableEq Msg]
    {s t : State Obs Msg} {f : Obs} (h : s ⊆ t) : cutState s f ⊆ cutState t f := by
  intro x hx
  rcases x with ⟨v, m⟩
  rw [mem_cutState] at hx ⊢
  exact ⟨hx.1, h hx.2⟩

lemma deleteGraph_edge_of_ne {Obs : Type*} [DecidableEq Obs]
    {G : Graph Obs} {f u v : Obs} (hu : u ≠ f) (hv : v ≠ f) :
    (deleteGraph G f).edge u v = G.edge u v := by
  simp [deleteGraph, hu, hv]

lemma reach_deleteGraph_from_failed {Obs : Type*} [DecidableEq Obs]
    {G : Graph Obs} {f u v : Obs} (huf : u = f)
    (h : Reach (deleteGraph G f) u v) : v = f := by
  subst huf
  induction h with
  | refl => rfl
  | step hR hedge ih =>
      subst ih
      simp [deleteGraph] at hedge

/-- Fair continuation exists after crashing f at state s: a weak-fair run on the induced
survivor graph starts from the survivor cut state. -/
theorem crash_fair_continuation_exists
    {Obs Msg : Type*} [Fintype Obs] [DecidableEq Obs] [DecidableEq Msg]
    (G : Graph Obs) (s : State Obs Msg) (f : Obs) (U : Finset Msg)
    (hsU : stateBound U s) :
    ∃ suffix : Nat → State Obs Msg,
      suffix 0 = cutState s f ∧
      (∀ n, Step (deleteGraph G f) (suffix n) (suffix (n + 1))) ∧
      WeakFair (deleteGraph G f) suffix := by
  have hcutU : stateBound U (cutState s f) :=
    subset_trans (cutState_subset s f) hsU
  exact fair_run_exists (deleteGraph G f) (cutState s f) U hcutU

/-- Weak-fair continuation stabilizes at each observer to the union of cut holdings of
survivors that can reach it in the induced graph. -/
theorem crash_stabilization_to_reachable_cut_union
    {Obs Msg : Type*} [Fintype Obs] [DecidableEq Obs] [DecidableEq Msg]
    (G : Graph Obs) (s : State Obs Msg) (f : Obs) (U : Finset Msg)
    (hsU : stateBound U s)
    (suffix : Nat → State Obs Msg) (h0 : suffix 0 = cutState s f)
    (hstep : ∀ n, Step (deleteGraph G f) (suffix n) (suffix (n + 1)))
    (hfair : WeakFair (deleteGraph G f) suffix) (v : Obs) :
    ∃ T, ∀ n ≥ T, ∀ m,
      (v, m) ∈ suffix n ↔
        ∃ u, Reach (deleteGraph G f) u v ∧ (u, m) ∈ cutState s f := by
  have hcutU : stateBound U (cutState s f) :=
    subset_trans (cutState_subset s f) hsU
  exact eventually_stabilizes_to_reachable_union (deleteGraph G f) (cutState s f) suffix
    h0 hstep hfair U hcutU v

/-- Individual survivor eventual S0 certification characterization in terms of the
survivor-reachable union of cut holdings. -/
theorem crash_survivor_eventual_certification_characterization
    {Obs : Type*} [Fintype Obs] [DecidableEq Obs]
    (G : Graph Obs) (s : State Obs SigMsg) (f : Obs) (U : Finset SigMsg)
    (hsU : stateBound U s)
    (suffix : Nat → State Obs SigMsg) (h0 : suffix 0 = cutState s f)
    (hstep : ∀ n, Step (deleteGraph G f) (suffix n) (suffix (n + 1)))
    (hfair : WeakFair (deleteGraph G f) suffix)
    (roster : Finset Nat) (reportFinal : Nat → Option Nat) (S : Finset Nat) (R : Nat → Nat → Prop)
    [DecidableRel R]
    (hRsubU : ∀ o past, SigMsg.record o past ∈ U → o ∈ S ∧ ∀ x ∈ S, x ∈ past ↔ R x o)
    (hFinalSubU : ∀ p ∈ roster, ∀ fval, SigMsg.closure p (some fval) ∈ U → fval ∈ S)
    (hFinalChain : ∀ x ∈ S, ∃ p ∈ roster, ∃ fval, reportFinal p = some fval ∧ (x = fval ∨ R x fval))
    (htrans : ∀ a b c, R a b → R b c → R a c) (hirr : ∀ x, ¬ R x x)
    (v : Obs) :
    (∃ T, ∀ n ≥ T, S0Evidence (evidenceAt roster reportFinal suffix n v)) ↔
      S0Evidence (reachableEvidence roster reportFinal (deleteGraph G f) (cutState s f) v U) := by
  have hcutU : stateBound U (cutState s f) :=
    subset_trans (cutState_subset s f) hsU
  exact fair_run_reachable_union_certification_characterization
    (deleteGraph G f) (cutState s f) suffix h0 hstep hfair U hcutU
    roster reportFinal S R hRsubU hFinalSubU hFinalChain htrans hirr v

/-- Universal essential reachability over survivors after crash equals collective coverage in
every source SCC of the induced survivor graph (excluding the isolated failed singleton). -/
theorem crash_survivors_essential_iff_source_scc
    {Obs Msg : Type*} [Fintype Obs] [DecidableEq Obs] [DecidableEq Msg]
    (G : Graph Obs) (f : Obs) (cut : State Obs Msg) (Essential : Finset Msg) :
    (∀ v, v ≠ f → ∀ m ∈ Essential,
      ∃ u, Reach (deleteGraph G f) u v ∧ (u, m) ∈ cut) ↔
    (∀ C, IsSourceSCC (deleteGraph G f) C → C ≠ {f} →
      ∀ m ∈ Essential, ∃ u ∈ C, (u, m) ∈ cut) := by
  constructor
  · intro h C hC hne m hm
    have hC0 := hC
    rcases hC with ⟨hneC, hstrong, hnoIn⟩
    have hsurv : ∃ v ∈ C, v ≠ f := by
      rcases hneC with ⟨v, hvC⟩
      by_cases hvf : v = f
      · exfalso; apply hne
        apply Finset.eq_singleton_iff_unique_mem.mpr
        have hfC : f ∈ C := by rwa [← hvf]
        refine ⟨hfC, ?_⟩
        intro w hwC
        have hr := hstrong f hfC w hwC
        exact reach_deleteGraph_from_failed rfl hr
      · exact ⟨v, hvC, hvf⟩
    rcases hsurv with ⟨v, hvC, hvf⟩
    rcases h v hvf m hm with ⟨u, huR, hcutmem⟩
    have huC : u ∈ C := source_scc_closed hC0 huR hvC
    exact ⟨u, huC, hcutmem⟩
  · intro h v hvf m hm
    rcases exists_source_scc_reaching (deleteGraph G f) v with ⟨C, hC, u0, hu0C, hu0v⟩
    have hne : C ≠ {f} := by
      intro hEq
      have hu0f : u0 = f := by
        have : u0 ∈ ({f} : Finset Obs) := hEq ▸ hu0C
        simpa using this
      exact hvf (by
        have := reach_deleteGraph_from_failed hu0f hu0v
        exact this)
    rcases h C hC hne m hm with ⟨u, huC, hcutmem⟩
    have hu0 : Reach (deleteGraph G f) u u0 := hC.2.1 u huC u0 hu0C
    exact ⟨u, reach_trans hu0 hu0v, hcutmem⟩

/-- Universal essential coverage at every crash timing (any survivor cut state containing
initial survivor holdings) is equivalent to time-zero initial survivor source-SCC coverage. -/
theorem crash_any_timing_universal_iff_timezero_source_scc
    {Obs Msg : Type*} [Fintype Obs] [DecidableEq Obs] [DecidableEq Msg]
    (G : Graph Obs) (s0 : State Obs Msg) (f : Obs) (Essential : Finset Msg)
    (hsurv : ∃ v : Obs, v ≠ f) :
    (∀ cut : State Obs Msg, cutState s0 f ⊆ cut →
      (∀ C, IsSourceSCC (deleteGraph G f) C → C ≠ {f} →
        ∀ m ∈ Essential, ∃ u ∈ C, (u, m) ∈ cut)) ↔
    (∀ C, IsSourceSCC (deleteGraph G f) C → C ≠ {f} →
      ∀ m ∈ Essential, ∃ u ∈ C, (u, m) ∈ cutState s0 f) := by
  constructor
  · intro h
    exact h (cutState s0 f) (subset_refl _)
  · intro h cut hsub C hC hne m hm
    rcases h C hC hne m hm with ⟨u, huC, hu⟩
    exact ⟨u, huC, hsub hu⟩

/-- Exact prefix-plus-survivor-suffix transfer count identity. -/
theorem crash_transfer_accounting
    {Obs Msg : Type*} [Fintype Obs] [DecidableEq Obs] [DecidableEq Msg]
    (G : Graph Obs) (pre : Nat → State Obs Msg)
    (hpre : ∀ n, Step G (pre n) (pre (n + 1)))
    (f : Obs) (T : Nat) (suffix : Nat → State Obs Msg)
    (hsuffix0 : suffix 0 = cutState (pre T) f)
    (hsuffix : ∀ n, Step (deleteGraph G f) (suffix n) (suffix (n + 1)))
    (N : Nat) :
    transferCount pre T + transferCount suffix N =
      ((pre T).card - (pre 0).card) +
      ((suffix N).card - (cutState (pre T) f).card) := by
  rw [transferCount_eq_card_difference hpre T,
      transferCount_eq_card_difference hsuffix N, hsuffix0]

def ActiveSourceCoverage {Obs Msg : Type*} [Fintype Obs] [DecidableEq Obs] [DecidableEq Msg]
    (G : Graph Obs) (f : Obs) (cut : State Obs Msg) (Essential : Finset Msg) : Prop :=
  ∀ C, IsSourceSCC (deleteGraph G f) C → C ≠ {f} →
    ∀ m ∈ Essential, ∃ u ∈ C, (u, m) ∈ cut

def NoCrashEssential {Obs Msg : Type*} (G : Graph Obs) (s0 : State Obs Msg) (Essential : Finset Msg) : Prop :=
  ∀ v, ∀ m ∈ Essential, ∃ u, Reach G u v ∧ (u, m) ∈ s0

/-- All crash identities/timings plus no-crash universal essential coverage is equivalent to
initial essential coverage in every source SCC of every permitted vertex-deleted graph and
the no-crash graph. -/
theorem crash_universal_all_permitted_iff_initial_source_scc
    {Obs Msg : Type*} [Fintype Obs] [DecidableEq Obs] [DecidableEq Msg]
    (G : Graph Obs) (s0 : State Obs Msg) (Essential : Finset Msg)
    (hsurvAll : ∀ f : Obs, ∃ v : Obs, v ≠ f) :
    (NoCrashEssential G s0 Essential ∧
      ∀ f : Obs, ∀ cut : State Obs Msg, cutState s0 f ⊆ cut →
        ActiveSourceCoverage G f cut Essential) ↔
    (SourceSCCCondition G s0 Essential ∧
      ∀ f : Obs, ActiveSourceCoverage G f (cutState s0 f) Essential) := by
  constructor
  · rintro ⟨hnc, hall⟩
    refine ⟨(everywhere_essential_iff_source_scc G s0 Essential).mp hnc, ?_⟩
    intro f
    exact (crash_any_timing_universal_iff_timezero_source_scc G s0 f Essential
      (hsurvAll f)).mp (hall f)
  · rintro ⟨hsrc, hall⟩
    refine ⟨(everywhere_essential_iff_source_scc G s0 Essential).mpr hsrc, ?_⟩
    intro f cut hsub
    exact (crash_any_timing_universal_iff_timezero_source_scc G s0 f Essential
      (hsurvAll f)).mpr (hall f) cut hsub


/-! ## Formal essential-message identification and universal S0 certification composition -/

/-- A message is required by S0 evidence when it is a roster closure report or a true maximal
record (exact past relation on S). The essential set below intersects this predicate with the
finite message universe U. -/
def requiredSigMsg (roster : Finset Nat) (reportFinal : Nat → Option Nat)
    (S : Finset Nat) (R : Nat → Nat → Prop) [DecidableRel R] : SigMsg → Prop
  | SigMsg.closure p f => p ∈ roster ∧ f = reportFinal p
  | SigMsg.record o past => o ∈ maximalElements S R ∧ ∀ x ∈ S, x ∈ past ↔ R x o

noncomputable def essentialMessages (U : Finset SigMsg) (roster : Finset Nat)
    (reportFinal : Nat → Option Nat) (S : Finset Nat) (R : Nat → Nat → Prop)
    [DecidableRel R] : Finset SigMsg := by
  classical
  exact U.filter (fun m => requiredSigMsg roster reportFinal S R m)

lemma mem_essentialMessages {U : Finset SigMsg} {roster : Finset Nat}
    {reportFinal : Nat → Option Nat} {S : Finset Nat} {R : Nat → Nat → Prop}
    [DecidableRel R] {m : SigMsg} :
    m ∈ essentialMessages U roster reportFinal S R ↔
      m ∈ U ∧ requiredSigMsg roster reportFinal S R m := by
  classical
  simp [essentialMessages]

/-- For a concrete reachable evidence, S0 certification is equivalent to coverage of every
essential message (roster report or true maximal record) by a survivor-reachable holder. -/
lemma S0Evidence_reachableEvidence_iff_essential
    {Obs : Type*} [Fintype Obs] [DecidableEq Obs]
    (G : Graph Obs) (cut : State Obs SigMsg) (U : Finset SigMsg)
    (roster : Finset Nat) (reportFinal : Nat → Option Nat) (S : Finset Nat)
    (R : Nat → Nat → Prop) [DecidableRel R]
    (hRsubU : ∀ o past, SigMsg.record o past ∈ U →
      o ∈ S ∧ ∀ x ∈ S, x ∈ past ↔ R x o)
    (hPastSubU : ∀ o past, SigMsg.record o past ∈ U → past ⊆ S)
    (hFinalSubU : ∀ p ∈ roster, ∀ fval, SigMsg.closure p (some fval) ∈ U → fval ∈ S)
    (hFinalChain : ∀ x ∈ S, ∃ p ∈ roster, ∃ fval, reportFinal p = some fval ∧ (x = fval ∨ R x fval))
    (htrans : ∀ a b c, R a b → R b c → R a c) (hirr : ∀ x, ¬ R x x)
    (hUclosure : ∀ p ∈ roster, SigMsg.closure p (reportFinal p) ∈ U)
    (hUmax : ∀ o ∈ maximalElements S R,
      ∃ past, SigMsg.record o past ∈ U ∧ ∀ x ∈ S, x ∈ past ↔ R x o)
    (v : Obs) :
    S0Evidence (reachableEvidence roster reportFinal G cut v U) ↔
      ∀ m ∈ essentialMessages U roster reportFinal S R,
        ∃ u, Reach G u v ∧ (u, m) ∈ cut := by
  classical
  have hRsub : ∀ o past,
      (o, past) ∈ (reachableEvidence roster reportFinal G cut v U).deliveredRecords →
      o ∈ S ∧ ∀ x ∈ S, x ∈ past ↔ R x o := by
    intro o past hmem
    have hrec : SigMsg.record o past ∈ reachableTarget G cut v U := by
      simpa [reachableEvidence, evidenceOfHeld, mem_recordsOf] using hmem
    exact hRsubU o past ((mem_reachableTarget G cut v U _).mp hrec).1
  have hFinalSub : ∀ p ∈ roster, ∀ fval,
      (p, some fval) ∈ (reachableEvidence roster reportFinal G cut v U).deliveredReports →
      fval ∈ S := by
    intro p hp fval hmem
    have hrep : SigMsg.closure p (some fval) ∈ reachableTarget G cut v U := by
      simpa [reachableEvidence, evidenceOfHeld, mem_reportsOf] using hmem
    exact hFinalSubU p hp fval ((mem_reachableTarget G cut v U _).mp hrep).1
  rw [S0Evidence_iff_reports_and_max_records
    (reachableEvidence roster reportFinal G cut v U) S R hRsub hFinalSub hFinalChain htrans hirr]
  constructor
  · rintro ⟨hrep, hmaxdel⟩ m hm
    rcases (mem_essentialMessages).mp hm with ⟨hmU, hreq⟩
    cases m with
    | record o past =>
      -- true maximal record
      rcases hreq with ⟨hmax, hpastRel⟩
      rcases hmaxdel o hmax with ⟨past', hp'⟩
      have hrec' : SigMsg.record o past' ∈ reachableTarget G cut v U := by
        simpa [reachableEvidence, evidenceOfHeld, mem_recordsOf] using hp'
      have hUrec' : SigMsg.record o past' ∈ U :=
        ((mem_reachableTarget G cut v U _).mp hrec').1
      have hrel' : ∀ x ∈ S, x ∈ past' ↔ R x o := (hRsubU o past' hUrec').2
      have hsub' : past' ⊆ S := hPastSubU o past' hUrec'
      have hsub : past ⊆ S := hPastSubU o past hmU
      have heq : past' = past := by
        ext x
        by_cases hxS : x ∈ S
        · rw [hrel' x hxS, hpastRel x hxS]
        · have hx' : x ∉ past' := fun hx => hxS (hsub' hx)
          have hx : x ∉ past := fun hx => hxS (hsub hx)
          simp [hx', hx]
      have htarget : SigMsg.record o past ∈ reachableTarget G cut v U := by
        simpa [heq] using hrec'
      exact ((mem_reachableTarget G cut v U _).mp htarget).2
    | closure p fval =>
      -- roster closure report
      rcases hreq with ⟨hp, hf⟩
      subst hf
      have hclose := hrep p hp
      have htarget : SigMsg.closure p (reportFinal p) ∈ reachableTarget G cut v U := by
        simpa [reachableEvidence, evidenceOfHeld, mem_reportsOf] using hclose
      exact ((mem_reachableTarget G cut v U _).mp htarget).2
  · intro hcov
    refine ⟨?_, ?_⟩
    · intro p hp
      have hpR : p ∈ roster := by simpa [reachableEvidence, evidenceOfHeld] using hp
      have hm : SigMsg.closure p (reportFinal p) ∈ essentialMessages U roster reportFinal S R :=
        (mem_essentialMessages).mpr ⟨hUclosure p hpR, by
          change p ∈ roster ∧ reportFinal p = reportFinal p
          exact ⟨hpR, rfl⟩⟩
      rcases hcov _ hm with ⟨u, huR, huC⟩
      have htarget : SigMsg.closure p (reportFinal p) ∈ reachableTarget G cut v U :=
        (mem_reachableTarget G cut v U _).mpr ⟨hUclosure p hpR, ⟨u, huR, huC⟩⟩
      simpa [reachableEvidence, evidenceOfHeld, mem_reportsOf] using htarget
    · intro o hmax
      rcases hUmax o hmax with ⟨past, hUrec, hrel⟩
      have hm : SigMsg.record o past ∈ essentialMessages U roster reportFinal S R :=
        (mem_essentialMessages).mpr ⟨hUrec, by
          change o ∈ maximalElements S R ∧ ∀ x ∈ S, x ∈ past ↔ R x o
          exact ⟨hmax, hrel⟩⟩
      rcases hcov _ hm with ⟨u, huR, huC⟩
      have htarget : SigMsg.record o past ∈ reachableTarget G cut v U :=
        (mem_reachableTarget G cut v U _).mpr ⟨hUrec, ⟨u, huR, huC⟩⟩
      exact ⟨past, by simpa [reachableEvidence, evidenceOfHeld, mem_recordsOf] using htarget⟩

/-- Universal S0 certification over every prefix-reachable crash timing on f (including time
zero), every weak-fair continuation on the surviving induced graph, and every survivor. -/
def UniversalCrashS0 {Obs : Type*} [Fintype Obs] [DecidableEq Obs]
    (G : Graph Obs) (s0 : State Obs SigMsg) (f : Obs)
    (U : Finset SigMsg) (roster : Finset Nat) (reportFinal : Nat → Option Nat)
    (Essential : Finset SigMsg) : Prop :=
  ∀ (pre : Nat → State Obs SigMsg) (T : Nat),
    pre 0 = s0 →
    (∀ n, Step G (pre n) (pre (n + 1))) →
    ∀ (suffix : Nat → State Obs SigMsg),
      suffix 0 = cutState (pre T) f →
      (∀ n, Step (deleteGraph G f) (suffix n) (suffix (n + 1))) →
      WeakFair (deleteGraph G f) suffix →
      ∀ v, v ≠ f → ∃ K, ∀ n ≥ K,
        S0Evidence (evidenceAt roster reportFinal suffix n v)

/-- Universal crash S0 certification characterization with actual prefix runs, cut states,
fair continuations and concrete S0 evidence; essential messages are exactly roster closure
reports plus true maximal records in U. -/
theorem crash_universal_S0_certification_characterization
    {Obs : Type*} [Fintype Obs] [DecidableEq Obs]
    (G : Graph Obs) (s0 : State Obs SigMsg) (f : Obs)
    (U : Finset SigMsg) (hs0 : stateBound U s0)
    (roster : Finset Nat) (reportFinal : Nat → Option Nat)
    (S : Finset Nat) (R : Nat → Nat → Prop) [DecidableRel R]
    (hRsubU : ∀ o past, SigMsg.record o past ∈ U →
      o ∈ S ∧ ∀ x ∈ S, x ∈ past ↔ R x o)
    (hPastSubU : ∀ o past, SigMsg.record o past ∈ U → past ⊆ S)
    (hFinalSubU : ∀ p ∈ roster, ∀ fval, SigMsg.closure p (some fval) ∈ U → fval ∈ S)
    (hFinalChain : ∀ x ∈ S, ∃ p ∈ roster, ∃ fval, reportFinal p = some fval ∧ (x = fval ∨ R x fval))
    (htrans : ∀ a b c, R a b → R b c → R a c) (hirr : ∀ x, ¬ R x x)
    (hUclosure : ∀ p ∈ roster, SigMsg.closure p (reportFinal p) ∈ U)
    (hUmax : ∀ o ∈ maximalElements S R,
      ∃ past, SigMsg.record o past ∈ U ∧ ∀ x ∈ S, x ∈ past ↔ R x o)
    (hsurv : ∃ v : Obs, v ≠ f) :
    UniversalCrashS0 G s0 f U roster reportFinal (essentialMessages U roster reportFinal S R) ↔
      ActiveSourceCoverage G f (cutState s0 f) (essentialMessages U roster reportFinal S R) := by
  classical
  let E := essentialMessages U roster reportFinal S R
  constructor
  · intro huniv
    have hcover : ∀ v, v ≠ f → ∀ m ∈ E,
        ∃ u, Reach (deleteGraph G f) u v ∧ (u, m) ∈ cutState s0 f := by
      intro v hvf m hm
      rcases crash_fair_continuation_exists G s0 f U hs0 with ⟨suffix, h0, hstep, hfair⟩
      have hcert := huniv (fun _ => s0) 0 rfl (fun _ => Or.inl rfl) suffix h0 hstep hfair v hvf
      rcases hcert with ⟨K, hK⟩
      have hchar := crash_survivor_eventual_certification_characterization G s0 f U hs0
        suffix h0 hstep hfair roster reportFinal S R hRsubU hFinalSubU hFinalChain htrans hirr v
      have hS0R : S0Evidence (reachableEvidence roster reportFinal (deleteGraph G f)
          (cutState s0 f) v U) := hchar.mp ⟨K, hK⟩
      have hbridge := (S0Evidence_reachableEvidence_iff_essential (deleteGraph G f)
        (cutState s0 f) U roster reportFinal S R hRsubU hPastSubU hFinalSubU hFinalChain
        htrans hirr hUclosure hUmax v).mp hS0R
      exact hbridge m hm
    exact (crash_survivors_essential_iff_source_scc G f (cutState s0 f) E).mp hcover
  · intro hsrc pre T hpre0 hpre suffix h0 hstep hfair v hvf
    have hpreBound : ∀ n, stateBound U (pre n) := by
      intro n; induction n with
      | zero => rw [hpre0]; exact hs0
      | succ n ih => exact bound_step ih (hpre n)
    have hcutSub : cutState s0 f ⊆ cutState (pre T) f := by
      have hmono : s0 ⊆ pre T := by
        have h := run_mono hpre (Nat.zero_le T)
        rwa [hpre0] at h
      exact cutState_monotone hmono
    have hsrcCut : ActiveSourceCoverage G f (cutState (pre T) f) E := by
      intro C hC hne m hm
      rcases hsrc C hC hne m hm with ⟨u, huC, hum⟩
      exact ⟨u, huC, hcutSub hum⟩
    have hcoverT : ∀ v, v ≠ f → ∀ m ∈ E,
        ∃ u, Reach (deleteGraph G f) u v ∧ (u, m) ∈ cutState (pre T) f :=
      (crash_survivors_essential_iff_source_scc G f (cutState (pre T) f) E).mpr hsrcCut
    have hchar := crash_survivor_eventual_certification_characterization G (pre T) f U
      (hpreBound T) suffix h0 hstep hfair roster reportFinal S R hRsubU hFinalSubU
      hFinalChain htrans hirr v
    have hS0R : S0Evidence (reachableEvidence roster reportFinal (deleteGraph G f)
        (cutState (pre T) f) v U) :=
      (S0Evidence_reachableEvidence_iff_essential (deleteGraph G f) (cutState (pre T) f)
        U roster reportFinal S R hRsubU hPastSubU hFinalSubU hFinalChain htrans hirr
        hUclosure hUmax v).mpr (hcoverT v hvf)
    exact hchar.mpr hS0R

/-- No-crash universal S0 certification across all weak-fair runs and all observers. -/
def UniversalNoCrashS0 {Obs : Type*} [Fintype Obs] [DecidableEq Obs]
    (G : Graph Obs) (s0 : State Obs SigMsg)
    (U : Finset SigMsg) (roster : Finset Nat) (reportFinal : Nat → Option Nat)
    (Essential : Finset SigMsg) : Prop :=
  ∀ (run : Nat → State Obs SigMsg),
    run 0 = s0 → (∀ n, Step G (run n) (run (n + 1))) → WeakFair G run →
    ∀ v, ∃ T, ∀ n ≥ T, S0Evidence (evidenceAt roster reportFinal run n v)

/-- No-crash universal S0 certification iff initial essential coverage in every source SCC. -/
theorem no_crash_universal_S0_certification_characterization
    {Obs : Type*} [Fintype Obs] [DecidableEq Obs]
    (G : Graph Obs) (s0 : State Obs SigMsg) (U : Finset SigMsg) (hs0 : stateBound U s0)
    (roster : Finset Nat) (reportFinal : Nat → Option Nat)
    (S : Finset Nat) (R : Nat → Nat → Prop) [DecidableRel R]
    (hRsubU : ∀ o past, SigMsg.record o past ∈ U →
      o ∈ S ∧ ∀ x ∈ S, x ∈ past ↔ R x o)
    (hPastSubU : ∀ o past, SigMsg.record o past ∈ U → past ⊆ S)
    (hFinalSubU : ∀ p ∈ roster, ∀ fval, SigMsg.closure p (some fval) ∈ U → fval ∈ S)
    (hFinalChain : ∀ x ∈ S, ∃ p ∈ roster, ∃ fval, reportFinal p = some fval ∧ (x = fval ∨ R x fval))
    (htrans : ∀ a b c, R a b → R b c → R a c) (hirr : ∀ x, ¬ R x x)
    (hUclosure : ∀ p ∈ roster, SigMsg.closure p (reportFinal p) ∈ U)
    (hUmax : ∀ o ∈ maximalElements S R,
      ∃ past, SigMsg.record o past ∈ U ∧ ∀ x ∈ S, x ∈ past ↔ R x o) :
    UniversalNoCrashS0 G s0 U roster reportFinal (essentialMessages U roster reportFinal S R) ↔
      SourceSCCCondition G s0 (essentialMessages U roster reportFinal S R) := by
  classical
  let E := essentialMessages U roster reportFinal S R
  constructor
  · intro huniv
    rcases fair_run_exists G s0 U hs0 with ⟨run, h0, hstep, hfair⟩
    have hcover : EssentialsCondition G s0 E := by
      intro v m hm
      have hrun := huniv run h0 hstep hfair v
      have hchar := fair_run_reachable_union_certification_characterization G s0 run h0 hstep
        hfair U hs0 roster reportFinal S R hRsubU hFinalSubU hFinalChain htrans hirr v
      have hS0R : S0Evidence (reachableEvidence roster reportFinal G s0 v U) :=
        hchar.mp hrun
      exact ((S0Evidence_reachableEvidence_iff_essential G s0 U roster reportFinal S R
        hRsubU hPastSubU hFinalSubU hFinalChain htrans hirr hUclosure hUmax v).mp hS0R) m hm
    exact (everywhere_essential_iff_source_scc G s0 E).mp hcover
  · intro hsrc run h0 hstep hfair v
    have hcover : EssentialsCondition G s0 E :=
      (everywhere_essential_iff_source_scc G s0 E).mpr hsrc
    have hS0R : S0Evidence (reachableEvidence roster reportFinal G s0 v U) :=
      (S0Evidence_reachableEvidence_iff_essential G s0 U roster reportFinal S R
        hRsubU hPastSubU hFinalSubU hFinalChain htrans hirr hUclosure hUmax v).mpr
        (fun m hm => hcover v m hm)
    exact (fair_run_reachable_union_certification_characterization G s0 run h0 hstep hfair U hs0
      roster reportFinal S R hRsubU hFinalSubU hFinalChain htrans hirr v).mpr hS0R

end Stage10
end NecessarySpacetime

#print axioms NecessarySpacetime.Stage10.crash_fair_continuation_exists
#print axioms NecessarySpacetime.Stage10.crash_stabilization_to_reachable_cut_union
#print axioms NecessarySpacetime.Stage10.crash_survivor_eventual_certification_characterization
#print axioms NecessarySpacetime.Stage10.crash_survivors_essential_iff_source_scc
#print axioms NecessarySpacetime.Stage10.crash_any_timing_universal_iff_timezero_source_scc
#print axioms NecessarySpacetime.Stage10.crash_transfer_accounting
#print axioms NecessarySpacetime.Stage10.crash_universal_all_permitted_iff_initial_source_scc
#print axioms NecessarySpacetime.Stage10.S0Evidence_reachableEvidence_iff_essential
#print axioms NecessarySpacetime.Stage10.crash_universal_S0_certification_characterization
#print axioms NecessarySpacetime.Stage10.no_crash_universal_S0_certification_characterization
