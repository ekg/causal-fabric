import Mathlib.Data.Finset.Basic
set_option maxHeartbeats 400000
set_option maxRecDepth 100000
set_option linter.unusedVariables false
namespace NecessaryCausalGeometry.Stage4
open Classical

section GeneralNetwork
variable {S : Type}
abbrev State (S : Type) := S → Bool
abbrev LocalRule (S : Type) := State S → Bool
noncomputable def stepAt (f : LocalRule S) (i : S) (x : State S) : State S :=
  fun k => if k = i then f x else x k
noncomputable def step (rule : S → LocalRule S) (e : S) (x : State S) : State S :=
  stepAt (rule e) e x
noncomputable def run (rule : S → LocalRule S) : List S → State S → State S
  | [], x => x
  | e :: es, x => run rule es (step rule e x)
def RespectsDeps (rule : S → LocalRule S) (deps : S → Finset S) : Prop :=
  ∀ (i : S) (x y : State S), (∀ j ∈ deps i, x j = y j) → rule i x = rule i y
inductive DepPath (deps : S → Finset S) : S → S → Nat → Prop
  | nil (a : S) : DepPath deps a a 0
  | cons {a b c : S} {n : Nat} : a ∈ deps b → DepPath deps b c n → DepPath deps a c (n + 1)
lemma step_other (rule : S → LocalRule S) (e k : S) (h : k ≠ e) (x : State S) :
    step rule e x k = x k := by simp [step, stepAt, h]
lemma diff_of_rule_neq (rule : S → LocalRule S) (deps : S → Finset S)
    (hresp : RespectsDeps rule deps) (e : S) (x y : State S)
    (hne : rule e x ≠ rule e y) : ∃ j ∈ deps e, x j ≠ y j := by
  by_contra h; push_neg at h; exact hne (hresp e x y h)
lemma run_cone_general (rule : S → LocalRule S) (deps : S → Finset S)
    (hresp : RespectsDeps rule deps) :
    ∀ (w : List S) (x y : State S) (v : S),
      run rule w x v ≠ run rule w y v →
      ∃ a : S, x a ≠ y a ∧ ∃ m ≤ w.length, DepPath deps a v m := by
  intro w; induction w with
  | nil => intro x y v hne; exact ⟨v, hne, 0, by simp, DepPath.nil v⟩
  | cons e es ih =>
      intro x y v hne
      let x' := step rule e x; let y' := step rule e y
      have hdiff : run rule es x' v ≠ run rule es y' v := by simpa [run, x', y'] using hne
      obtain ⟨a, hxa, m, hm, path⟩ := ih x' y' v hdiff
      by_cases hinit : x a ≠ y a
      · exact ⟨a, hinit, m, by simp; omega, path⟩
      · push_neg at hinit
        have hstepdiff : x' a ≠ y' a := hxa
        have hae : a = e := by
          by_contra hneae
          exact hstepdiff (by
            rw [show x' = step rule e x from rfl, show y' = step rule e y from rfl]
            rw [step_other rule e a hneae x, step_other rule e a hneae y, hinit])
        rw [hae] at hstepdiff path
        have hrne : rule e x ≠ rule e y := by
          intro heq; apply hstepdiff; simp [x', y', step, stepAt, heq]
        obtain ⟨b, hbd, hxb⟩ := diff_of_rule_neq rule deps hresp e x y hrne
        refine ⟨b, hxb, m + 1, ?_, DepPath.cons hbd path⟩
        simp at hm ⊢; omega

theorem general_cone_bound (rule : S → LocalRule S) (deps : S → Finset S)
    (hresp : RespectsDeps rule deps) (w : List S) (x y : State S) (v : S)
    (hdiff : run rule w x v ≠ run rule w y v) :
    ∃ a : S, x a ≠ y a ∧ ∃ m ≤ w.length, DepPath deps a v m :=
  run_cone_general rule deps hresp w x y v hdiff
end GeneralNetwork

section AbstractCalibration
variable {M O Q V : Type}
structure Calibration where
  C : M → Prop
  obs : M → O
  query : M → Q → V
def ObservationSound (K : Calibration (M:=M) (O:=O) (Q:=Q) (V:=V)) : Prop :=
  ∀ x c, K.C c → K.obs x = K.obs c → K.C x
theorem calibration_soundness
    (K : Calibration (M:=M) (O:=O) (Q:=Q) (V:=V))
    (hSound : ObservationSound K)
    (o : O) (q : Q) (v : V)
    (hunanimous : ∀ c, K.C c → K.obs c = o → K.query c q = v)
    (x : M) (hx : K.obs x = o)
    (hClass : ∃ c, K.C c ∧ K.obs c = o) :
    K.C x ∧ K.query x q = v := by
  obtain ⟨c, hc, hco⟩ := hClass
  have hCx : K.C x := hSound x c hc (by rw [hx, hco])
  have hqx : K.query x q = v := hunanimous x hCx (by rw [hx])
  exact ⟨hCx, hqx⟩
end AbstractCalibration

section PhysicalLift
structure LiftModel where
  opSig : Nat
  physInv : Nat
theorem physical_lift_no_operational_identifiability
    (A B : LiftModel) (hop : A.opSig = B.opSig) (hphys : A.physInv ≠ B.physInv) :
    ¬ ∃ F : Nat → Nat, F A.opSig = A.physInv ∧ F B.opSig = B.physInv := by
  intro h
  rcases h with ⟨F, hA, hB⟩
  rw [hop] at hA
  exact hphys (hA.symm.trans hB)
end PhysicalLift

#print axioms NecessaryCausalGeometry.Stage4.general_cone_bound
#print axioms NecessaryCausalGeometry.Stage4.calibration_soundness
#print axioms NecessaryCausalGeometry.Stage4.physical_lift_no_operational_identifiability
end NecessaryCausalGeometry.Stage4
