import Mathlib

/-! Round-30 exact joint support-cover characterization for finite deterministic
availability specifications. Supports are derived from reachable joint
configurations and a refinement map; the module proves exact refusal behavior,
output consistency, support transition containment/I-closure and trace
realization, plus a nonvacuous shared-action collective-refusal instance. -/
namespace NecessaryOrganizationMathlib
namespace Round30
namespace CausalJointCover

open Classical

structure Ctx where
  ι : Type
  R : Type
  A : Type
  instFintypeIota : Fintype ι
  instDecEqIota : DecidableEq ι
  instFintypeR : Fintype R
  instDecEqR : DecidableEq R
  q0 : R
  part : A → ι → Bool
  mask : A → R → Bool
  nxt : A → R → R
  obs : ι → R → Bool
  stutter : ∀ a q, mask a q = false → nxt a q = q

attribute [instance] Ctx.instFintypeIota Ctx.instDecEqIota Ctx.instFintypeR Ctx.instDecEqR

namespace Ctx
variable (C : Ctx)
def run (q : C.R) : List C.A → C.R
  | [] => q
  | a :: l => run (C.nxt a q) l
@[simp] lemma run_nil (q : C.R) : C.run q [] = q := rfl
@[simp] lemma run_cons (q : C.R) (a : C.A) (l : List C.A) :
    C.run q (a :: l) = C.run (C.nxt a q) l := rfl
end Ctx

structure Network (C : Ctx) where
  S : C.ι → Type
  s0 : ∀ i, S i
  out : ∀ i, S i → Bool
  step : ∀ i, S i → C.A → Option (S i)

namespace Network
variable {C : Ctx} (N : Network C)

def Config := ∀ i, N.S i
def init : Config N := N.s0

def enabled (c : Config N) (a : C.A) : Prop :=
  ∀ i, C.part a i = true → (N.step i (c i) a).isSome

noncomputable def localNext (i : C.ι) (s : N.S i) (a : C.A) : N.S i :=
  (N.step i s a).getD s

lemma localNext_eq_of_some {i : C.ι} {s : N.S i} {a : C.A} {t : N.S i}
    (h : N.step i s a = some t) : N.localNext i s a = t := by
  simp [Network.localNext, h]

noncomputable def fire (c : Config N) (a : C.A) : Config N := by
  classical
  exact if h : enabled N c a then
    (fun i => if hp : C.part a i = true then N.localNext i (c i) a else c i)
  else c

lemma fire_of_enabled {c : Config N} {a : C.A} (h : N.enabled c a) :
    N.fire c a = fun i => if C.part a i = true then N.localNext i (c i) a else c i := by
  classical
  funext i
  simp [Network.fire, h]

lemma fire_of_not_enabled {c : Config N} {a : C.A} (h : ¬ N.enabled c a) :
    N.fire c a = c := by
  classical
  simp [Network.fire, h]

lemma fire_apply_enabled_part {c : Config N} {a : C.A} (h : N.enabled c a) {i : C.ι}
    (hp : C.part a i = true) :
    N.fire c a i = N.localNext i (c i) a := by
  rw [N.fire_of_enabled h]
  simp [hp]

lemma fire_apply_not_part {c : Config N} {a : C.A} (h : N.enabled c a) {i : C.ι}
    (hp : C.part a i = false) :
    N.fire c a i = c i := by
  rw [N.fire_of_enabled h]
  simp [hp]

noncomputable def run (c : Config N) : List C.A → Config N
  | [] => c
  | a :: l => run (N.fire c a) l

def Reach (c : Config N) : Prop := ∃ w : List C.A, N.run N.init w = c

@[simp] lemma run_nil (c : Config N) : N.run c [] = c := rfl
@[simp] lemma run_cons (c : Config N) (a : C.A) (l : List C.A) :
    N.run c (a :: l) = N.run (N.fire c a) l := rfl

lemma run_append (c : Config N) (u v : List C.A) :
    N.run c (u ++ v) = N.run (N.run c u) v := by
  induction u generalizing c with
  | nil => simp
  | cons a u ih => simp [Network.run, ih]

lemma init_reach : N.Reach N.init := ⟨[], rfl⟩

lemma fire_reach {c : Config N} (h : N.Reach c) (a : C.A) : N.Reach (N.fire c a) := by
  obtain ⟨w, hw⟩ := h
  exact ⟨w ++ [a], by rw [N.run_append, hw]; rfl⟩

lemma run_reach (w : List C.A) : N.Reach (N.run N.init w) := ⟨w, rfl⟩

noncomputable def supp (rho : Config N → C.R) (i : C.ι) (s : N.S i) : Finset C.R := by
  classical
  exact Finset.univ.filter (fun q => ∃ c : Config N, N.Reach c ∧ c i = s ∧ rho c = q)

lemma mem_supp_iff (rho : Config N → C.R) (i : C.ι) (s : N.S i) (q : C.R) :
    q ∈ N.supp rho i s ↔ ∃ c : Config N, N.Reach c ∧ c i = s ∧ rho c = q := by
  classical
  simp [supp]

lemma mem_supp_of_reach (rho : Config N → C.R) {c : Config N} (hc : N.Reach c) (i : C.ι) :
    rho c ∈ N.supp rho i (c i) := by
  rw [N.mem_supp_iff]
  exact ⟨c, hc, rfl, rfl⟩

structure Refines (rho : Config N → C.R) : Prop where
  init_eq : rho N.init = C.q0
  out_eq : ∀ c, N.Reach c → ∀ i, N.out i (c i) = C.obs i (rho c)
  mask_eq : ∀ c, N.Reach c → ∀ a, (C.mask a (rho c) = true) ↔ N.enabled c a
  step_eq : ∀ c, N.Reach c → ∀ a, rho (N.fire c a) = C.nxt a (rho c)

lemma support_output_const (rho) (hR : N.Refines rho) (i : C.ι) (s : N.S i)
    {q1 q2 : C.R} (h1 : q1 ∈ N.supp rho i s) (h2 : q2 ∈ N.supp rho i s) :
    C.obs i q1 = C.obs i q2 := by
  obtain ⟨c1, hc1, hc1i, hq1⟩ := (N.mem_supp_iff rho i s q1).1 h1
  obtain ⟨c2, hc2, hc2i, hq2⟩ := (N.mem_supp_iff rho i s q2).1 h2
  have e1 := hR.out_eq c1 hc1 i
  have e2 := hR.out_eq c2 hc2 i
  rw [hc1i, hq1] at e1
  rw [hc2i, hq2] at e2
  exact e1.symm.trans e2

lemma support_refusal_iff (rho) (hR : N.Refines rho) {c : Config N} (hc : N.Reach c)
    (a : C.A) :
    C.mask a (rho c) = true ↔
      ∀ i, C.part a i = true →
        ∃ q' ∈ N.supp rho i (c i), C.mask a q' = true := by
  constructor
  · intro hm i hp
    exact ⟨rho c, N.mem_supp_of_reach rho hc i, hm⟩
  · intro hall
    have hen : N.enabled c a := by
      intro i hp
      obtain ⟨q', hq', hmq'⟩ := hall i hp
      obtain ⟨d, hdreach, hdi, hdq⟩ := (N.mem_supp_iff rho i (c i) q').1 hq'
      have hmd : C.mask a (rho d) = true := by rw [hdq]; exact hmq'
      have hend : N.enabled d a := (hR.mask_eq d hdreach a).mp hmd
      have hstep : (N.step i (d i) a).isSome := hend i hp
      rwa [hdi] at hstep
    exact (hR.mask_eq c hc a).mpr hen

lemma support_transition_containment (rho) (hR : N.Refines rho) {i : C.ι} {s : N.S i}
    {a : C.A} (hp : C.part a i = true) {q' : C.R}
    (hq : q' ∈ N.supp rho i s) (hm : C.mask a q' = true) :
    C.nxt a q' ∈ N.supp rho i (N.localNext i s a) := by
  obtain ⟨c, hc, hci, hqeq⟩ := (N.mem_supp_iff rho i s q').1 hq
  have hmaskd : C.mask a (rho c) = true := by rw [hqeq]; exact hm
  have hend : N.enabled c a := (hR.mask_eq c hc a).mp hmaskd
  have hstep : (N.step i s a).isSome := by
    have hs := hend i hp
    rwa [hci] at hs
  have hfire_i : (N.fire c a) i = N.localNext i s a := by
    rw [N.fire_apply_enabled_part hend hp, hci]
  rw [N.mem_supp_iff]
  refine ⟨N.fire c a, N.fire_reach hc a, hfire_i, ?_⟩
  rw [hR.step_eq c hc a, hqeq]

lemma support_nonparticipant_closure (rho) (hR : N.Refines rho) {i : C.ι} {s : N.S i}
    {a : C.A} (hp : C.part a i = false) {q' : C.R}
    (hq : q' ∈ N.supp rho i s) :
    C.nxt a q' ∈ N.supp rho i s := by
  obtain ⟨c, hc, hci, hqeq⟩ := (N.mem_supp_iff rho i s q').1 hq
  by_cases hm : C.mask a q' = true
  · have hmaskd : C.mask a (rho c) = true := by rw [hqeq]; exact hm
    have hend : N.enabled c a := (hR.mask_eq c hc a).mp hmaskd
    rw [N.mem_supp_iff]
    refine ⟨N.fire c a, N.fire_reach hc a, ?_, ?_⟩
    · rw [N.fire_apply_not_part hend hp, hci]
    · rw [hR.step_eq c hc a, hqeq]
  · have hmf : C.mask a q' = false := by
      cases h : C.mask a q' with
      | false => rfl
      | true => exact absurd h hm
    have hst : C.nxt a q' = q' := C.stutter a q' hmf
    rw [hst]
    rw [N.mem_supp_iff]
    exact ⟨c, hc, hci, hqeq⟩

lemma run_rho_from (rho) (hR : N.Refines rho) {c : Config N} (hc : N.Reach c)
    (w : List C.A) : rho (N.run c w) = C.run (rho c) w := by
  induction w generalizing c with
  | nil => rfl
  | cons a l ih =>
      have hfire : N.Reach (N.fire c a) := N.fire_reach hc a
      calc
        rho (N.run c (a :: l)) = rho (N.run (N.fire c a) l) := rfl
        _ = C.run (rho (N.fire c a)) l := ih hfire
        _ = C.run (C.nxt a (rho c)) l := by rw [hR.step_eq c hc a]
        _ = C.run (rho c) (a :: l) := rfl

lemma run_rho_eq (rho) (hR : N.Refines rho) (w : List C.A) :
    rho (N.run N.init w) = C.run C.q0 w := by
  have := N.run_rho_from rho hR N.init_reach w
  rw [hR.init_eq] at this
  exact this

theorem realizes_availability (rho) (hR : N.Refines rho) (w : List C.A) :
    (∀ i, N.out i (N.run N.init w i) = C.obs i (C.run C.q0 w)) ∧
    (∀ a, (C.mask a (C.run C.q0 w) = true) ↔ N.enabled (N.run N.init w) a) := by
  have hreach := N.run_reach w
  have hrho := N.run_rho_eq rho hR w
  constructor
  · intro i
    have h := hR.out_eq (N.run N.init w) hreach i
    rwa [hrho] at h
  · intro a
    have h := hR.mask_eq (N.run N.init w) hreach a
    rwa [hrho] at h

end Network

-- Nonvacuous shared-action chain instance: two components, shared action q0 -> q1,
-- disabled at q1; component false refuses at q1 while component true stays ready.
abbrev chainCtx : Ctx := {
  ι := Bool
  R := Bool
  A := Unit
  instFintypeIota := inferInstance
  instDecEqIota := inferInstance
  instFintypeR := inferInstance
  instDecEqR := inferInstance
  q0 := false
  part := fun _ _ => true
  mask := fun _ q => !q
  nxt := fun _ _ => true
  obs := fun _ _ => false
  stutter := by intro a q h; cases q <;> simp_all
}

abbrev chainStep (i : Bool) (s : Bool) (_ : Unit) : Option Bool :=
  match i, s with
  | false, false => some true
  | false, true => none
  | true, _ => some false

abbrev chainNet : Network chainCtx := {
  S := fun _ : chainCtx.ι => Bool
  s0 := fun _ => false
  out := fun _ _ => false
  step := fun i s a => chainStep i s a
}

@[simp] lemma chainStep_false_false : chainStep false false () = some true := rfl
@[simp] lemma chainStep_false_true : chainStep false true () = none := rfl
@[simp] lemma chainStep_true (s : Bool) : chainStep true s () = some false := rfl

def chainRho (c : Network.Config chainNet) : chainCtx.R := c false

lemma chain_enabled_iff (c : Network.Config chainNet) :
    chainNet.enabled c () ↔ c false = false := by
  constructor
  · intro hen
    have h0 := hen false (by rfl)
    cases hcf : c false
    · rfl
    · simp [chainNet, chainStep, hcf] at h0
  · intro hcf i hp
    cases i
    · simp [chainNet, chainStep, hcf]
    · simp [chainNet, chainStep]

lemma chain_refines : chainNet.Refines chainRho := by
  constructor
  · rfl
  · intro c hc i; rfl
  · intro c hc a
    cases a
    have he := chain_enabled_iff c
    have hm : (chainCtx.mask () (chainRho c) = true) ↔ c false = false := by
      cases h : c false <;> simp [chainCtx, chainRho, h]
    exact hm.trans he.symm
  · intro c hc a
    cases a
    by_cases hcf : c false = false
    · have hen : chainNet.enabled c () := (chain_enabled_iff c).2 hcf
      rw [Network.fire_of_enabled _ hen]
      simp [chainRho, chainCtx, chainNet, chainStep, Network.localNext, hcf]
    · have hct : c false = true := by cases h : c false <;> simp_all
      have hnot : ¬ chainNet.enabled c () := by
        intro hen
        have := (chain_enabled_iff c).1 hen
        rw [hct] at this
        contradiction
      rw [Network.fire_of_not_enabled _ hnot]
      simp [chainRho, hct, chainCtx, chainNet, chainStep]

lemma chain_fire_preserves_true_false (c : Network.Config chainNet) (hc : c true = false)
    (a : chainCtx.A) : (chainNet.fire c a) true = false := by
  classical
  by_cases hen : chainNet.enabled c a
  · rw [Network.fire_apply_enabled_part _ hen (by rfl)]
    simp [Network.localNext, chainNet, chainStep]
  · rw [Network.fire_of_not_enabled _ hen]
    exact hc

lemma chain_run_true_false_from (c : Network.Config chainNet) (hc : c true = false)
    (w : List chainCtx.A) : (chainNet.run c w) true = false := by
  induction w generalizing c with
  | nil => exact hc
  | cons a l ih =>
      rw [Network.run_cons]
      exact ih (chainNet.fire c a) (chain_fire_preserves_true_false c hc a)

lemma chain_run_true_false (w : List chainCtx.A) :
    (chainNet.run chainNet.init w) true = false :=
  chain_run_true_false_from chainNet.init rfl w

theorem chain_collective_refusal :
    chainCtx.mask () (chainRho (chainNet.fire chainNet.init ())) = false ∧
    (∃ q' ∈ chainNet.supp chainRho true
        ((chainNet.fire chainNet.init ()) true), chainCtx.mask () q' = true) ∧
    (¬ ∃ q' ∈ chainNet.supp chainRho false
        ((chainNet.fire chainNet.init ()) false), chainCtx.mask () q' = true) := by
  let c1 := chainNet.fire chainNet.init ()
  have hen_init : chainNet.enabled chainNet.init () := by
    apply (chain_enabled_iff chainNet.init).2
    rfl
  have hc1_false : c1 false = true := by
    unfold c1
    rw [Network.fire_apply_enabled_part _ hen_init (by rfl)]
    have hinit0 : chainNet.init false = false := rfl
    rw [hinit0]
    exact Network.localNext_eq_of_some (N := chainNet) (i := false) (s := false)
      (a := ()) (t := true) chainStep_false_false
  have hc1_true : c1 true = false := by
    exact chain_fire_preserves_true_false _ rfl ()
  have hreach : chainNet.Reach c1 := chainNet.fire_reach chainNet.init_reach ()
  constructor
  · change chainCtx.mask () (c1 false) = false
    rw [hc1_false]
    rfl
  constructor
  · change ∃ q' ∈ chainNet.supp chainRho true (c1 true), chainCtx.mask () q' = true
    refine ⟨false, ?_, rfl⟩
    rw [chainNet.mem_supp_iff]
    refine ⟨chainNet.init, chainNet.init_reach, ?_, ?_⟩
    · change chainNet.init true = c1 true
      rw [hc1_true]
      rfl
    · rfl
  · change ¬ ∃ q' ∈ chainNet.supp chainRho false (c1 false), chainCtx.mask () q' = true
    intro hc
    obtain ⟨q', hq', hmq'⟩ := hc
    obtain ⟨d, hdreach, hdfalse, hqeq⟩ :=
      (chainNet.mem_supp_iff chainRho false (c1 false) q').1 hq'
    have hqtrue : q' = true := by
      rw [← hqeq]
      simp [chainRho, hdfalse, hc1_false]
    subst hqtrue
    simp [chainCtx, chainNet] at hmq'

end CausalJointCover
end Round30
end NecessaryOrganizationMathlib
