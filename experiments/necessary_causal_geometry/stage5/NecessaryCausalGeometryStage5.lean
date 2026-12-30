import Mathlib.Data.Fintype.Basic
set_option maxHeartbeats 400000
set_option maxRecDepth 100000
set_option linter.unusedVariables false
namespace NecessaryCausalGeometry.Stage5
open Classical

section ExactReachability
variable {S E : Type}
abbrev State (S : Type) := S → Bool
abbrev PairState (S : Type) := State S × State S
abbrev EventAction (S E : Type) := E → State S → State S

/-- General finite-network class: arbitrary event actions, initial pair predicate
parameterized by intervention site, and target predicate parameterized by read site.
Local rules, masks, broadcast, noise/damage/repair, control and gate semantics all
enter through `act` and the init/target predicates. -/
structure GeneralNetwork (S E : Type) where
  act : EventAction S E
  Init : S → PairState S → Prop
  Target : S → PairState S → Prop

def stepPair (N : GeneralNetwork S E) (e : E) (p : PairState S) : PairState S :=
  (N.act e p.1, N.act e p.2)

def runPair (N : GeneralNetwork S E) : List E → PairState S → PairState S
  | [], p => p
  | e :: es, p => runPair N es (stepPair N e p)

/-- Toggle/gate reachability graph: vertices are pair states; labelled edges are
single event transitions. -/
inductive ToggleGateReach (N : GeneralNetwork S E) : PairState S → PairState S → Prop
  | refl (p : PairState S) : ToggleGateReach N p p
  | step {p q r : PairState S} (e : E) :
      stepPair N e p = q → ToggleGateReach N q r → ToggleGateReach N p r

lemma graph_reach_of_word (N : GeneralNetwork S E) :
    ∀ (w : List E) (p q : PairState S), runPair N w p = q → ToggleGateReach N p q := by
  intro w
  induction w with
  | nil =>
      intro p q h
      subst h
      exact ToggleGateReach.refl p
  | cons e es ih =>
      intro p q h
      exact ToggleGateReach.step e rfl (ih (stepPair N e p) q h)

lemma word_of_graph_reach (N : GeneralNetwork S E) {p q : PairState S}
    (h : ToggleGateReach N p q) : ∃ w : List E, runPair N w p = q := by
  induction h with
  | refl p => exact ⟨[], rfl⟩
  | step e hpq hreach ih =>
      obtain ⟨w, hw⟩ := ih
      exact ⟨e :: w, by simp [runPair, hpq, hw]⟩

theorem toggle_gate_reachability_exact (N : GeneralNetwork S E) (p q : PairState S) :
    ToggleGateReach N p q ↔ ∃ w : List E, runPair N w p = q := by
  constructor
  · exact word_of_graph_reach N
  · intro h; obtain ⟨w, hw⟩ := h; exact graph_reach_of_word N w p q hw

def OperationalInfluence (N : GeneralNetwork S E) (u v : S) : Prop :=
  ∃ (p q : PairState S) (w : List E), N.Init u p ∧ runPair N w p = q ∧ N.Target v q

def GraphInfluence (N : GeneralNetwork S E) (u v : S) : Prop :=
  ∃ p q : PairState S, N.Init u p ∧ ToggleGateReach N p q ∧ N.Target v q

/-- Soundness and completeness of the toggle/gate reachability abstraction for
the broad class of all finite local Boolean networks with access, filter, masks,
broadcast, noise/damage/repair, control and gate parameters (encoded by act/Init/Target). -/
theorem toggle_gate_reachability_sound_and_complete (N : GeneralNetwork S E) (u v : S) :
    OperationalInfluence N u v ↔ GraphInfluence N u v := by
  constructor
  · intro h
    obtain ⟨p, q, w, hinit, hw, htgt⟩ := h
    exact ⟨p, q, hinit, (toggle_gate_reachability_exact N p q).mpr ⟨w, hw⟩, htgt⟩
  · intro h
    obtain ⟨p, q, hinit, hreach, htgt⟩ := h
    obtain ⟨w, hw⟩ := (toggle_gate_reachability_exact N p q).mp hreach
    exact ⟨p, q, w, hinit, hw, htgt⟩
end ExactReachability

section CertificateCalibration
variable {M O Cert Q V : Type}
/-- Calibration with explicit structural certificates/priors in addition to public
observation. -/
structure CertifiedCalibration where
  C : M → Prop
  obs : M → O
  cert : M → Cert
  query : M → Q → V
  accepts : O → Cert → Prop

def CertificateFaithful (K : CertifiedCalibration (M:=M) (O:=O) (Cert:=Cert) (Q:=Q) (V:=V)) : Prop :=
  ∀ x : M, K.accepts (K.obs x) (K.cert x) → K.C x

theorem certificate_calibration_soundness
    (K : CertifiedCalibration (M:=M) (O:=O) (Cert:=Cert) (Q:=Q) (V:=V))
    (hfaith : CertificateFaithful K)
    (o : O) (c : Cert) (q : Q) (v : V)
    (hacc : K.accepts o c)
    (hunanimous : ∀ m : M, K.C m → K.obs m = o → K.cert m = c → K.query m q = v)
    (x : M) (hobs : K.obs x = o) (hcert : K.cert x = c) :
    K.C x ∧ K.query x q = v := by
  have hxacc : K.accepts (K.obs x) (K.cert x) := by rw [hobs, hcert]; exact hacc
  have hCx : K.C x := hfaith x hxacc
  exact ⟨hCx, hunanimous x hCx hobs hcert⟩

theorem certificate_out_of_class_rejected
    (K : CertifiedCalibration (M:=M) (O:=O) (Cert:=Cert) (Q:=Q) (V:=V))
    (hfaith : CertificateFaithful K) (x : M) (hnot : ¬ K.C x) :
    ¬ K.accepts (K.obs x) (K.cert x) := by
  intro hacc
  exact hnot (hfaith x hacc)
end CertificateCalibration

#print axioms NecessaryCausalGeometry.Stage5.toggle_gate_reachability_exact
#print axioms NecessaryCausalGeometry.Stage5.toggle_gate_reachability_sound_and_complete
#print axioms NecessaryCausalGeometry.Stage5.certificate_calibration_soundness
#print axioms NecessaryCausalGeometry.Stage5.certificate_out_of_class_rejected
end NecessaryCausalGeometry.Stage5
