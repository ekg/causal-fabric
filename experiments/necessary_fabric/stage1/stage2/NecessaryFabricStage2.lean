/-!
  Necessary Fabric Stage 2 — policy-class retention theorems.

  Self-contained finite local-event semantics matching Stage 1:
  * `LocalEvent`, `applyEvent`, `runLocal`, `outputTrace` (initial obs,
    per-success obs, terminal disabled marker retaining prior observations);
  * behavioral equivalence/distinguishability, restoration;
  * deterministic state-feedback repair policies and observation-interface
    policies.

  Theorems (no custom axioms, no Mathlib imports):
  * `state_feedback_policy_retains_distinction`: if a deterministic policy
    depending only on the damaged state restores behavior for every state in S
    after damage, then damage preserves distinctions on S;
  * `observer_policy_retains_distinction`: the same for a deterministic policy
    depending only on a declared observation of the damaged state.
-/

namespace NecessaryFabric.Stage2

structure LocalEvent (n : Nat) (Q : Type) where
  read : List (Fin n)
  write : Fin n
  rule : List Q → Q → Option Q

abbrev LocalState (n : Nat) (Q : Type) := Fin n → Q

def applyEvent {n : Nat} {Q : Type} (x : LocalState n Q) (e : LocalEvent n Q) :
    Option (LocalState n Q) :=
  match e.rule (e.read.map x) (x e.write) with
  | none => none
  | some q => some (fun i => if i = e.write then q else x i)

def runLocal {n : Nat} {Q : Type} (x : LocalState n Q) :
    List (LocalEvent n Q) → Option (LocalState n Q)
  | [] => some x
  | e :: es =>
      match applyEvent x e with
      | none => none
      | some y => runLocal y es

inductive TraceEntry (n : Nat) (Q : Type) (Obs : Type) where
  | obs : Obs → TraceEntry n Q Obs
  | disabled : LocalEvent n Q → TraceEntry n Q Obs

def outputTail {n : Nat} {Q Obs : Type} (obs : LocalState n Q → Obs)
    (x : LocalState n Q) : List (LocalEvent n Q) → List (TraceEntry n Q Obs)
  | [] => []
  | e :: es =>
      match applyEvent x e with
      | none => [TraceEntry.disabled e]
      | some y => TraceEntry.obs (obs y) :: outputTail obs y es

def outputTrace {n : Nat} {Q Obs : Type} (obs : LocalState n Q → Obs)
    (x : LocalState n Q) (word : List (LocalEvent n Q)) : List (TraceEntry n Q Obs) :=
  TraceEntry.obs (obs x) :: outputTail obs x word

def output {n : Nat} {Q Obs : Type} (obs : LocalState n Q → Obs)
    (x : LocalState n Q) (word : List (LocalEvent n Q)) : List (TraceEntry n Q Obs) :=
  outputTrace obs x word

def BehEq {n : Nat} {Q Obs : Type} (obs : LocalState n Q → Obs)
    (x y : LocalState n Q) : Prop :=
  ∀ word : List (LocalEvent n Q), output obs x word = output obs y word

def Distinguishable {n : Nat} {Q Obs : Type} (obs : LocalState n Q → Obs)
    (x y : LocalState n Q) : Prop :=
  ∃ word : List (LocalEvent n Q), output obs x word ≠ output obs y word

def Restores {n : Nat} {Q Obs : Type} (obs : LocalState n Q → Obs)
    (damage : LocalState n Q → LocalState n Q)
    (repair : List (LocalEvent n Q)) (s : LocalState n Q) : Prop :=
  ∃ mid : LocalState n Q,
    runLocal (damage s) repair = some mid ∧ BehEq obs mid s

/-- Deterministic repair policy whose action word depends only on the damaged
    state. -/
def PolicyRestores {n : Nat} {Q Obs : Type} (obs : LocalState n Q → Obs)
    (damage : LocalState n Q → LocalState n Q)
    (policy : LocalState n Q → List (LocalEvent n Q))
    (s : LocalState n Q) : Prop :=
  Restores obs damage (policy (damage s)) s

/-- Deterministic repair policy whose action word depends only on a declared
    observation of the damaged state. -/
def ObsPolicyRestores {n : Nat} {Q Obs R : Type} (obs : LocalState n Q → Obs)
    (damage : LocalState n Q → LocalState n Q)
    (observe : LocalState n Q → R)
    (policy : R → List (LocalEvent n Q))
    (s : LocalState n Q) : Prop :=
  Restores obs damage (policy (observe (damage s))) s

theorem state_feedback_policy_retains_distinction
    {n : Nat} {Q Obs : Type}
    (obs : LocalState n Q → Obs)
    (damage : LocalState n Q → LocalState n Q)
    (policy : LocalState n Q → List (LocalEvent n Q))
    (S : LocalState n Q → Prop)
    (hrestore : ∀ s : LocalState n Q, S s → PolicyRestores obs damage policy s)
    {s t : LocalState n Q}
    (hs : S s) (ht : S t)
    (hdist : Distinguishable obs s t) : damage s ≠ damage t := by
  intro hEq
  rcases hrestore s hs with ⟨midS, hrunS, hbehS⟩
  rcases hrestore t ht with ⟨midT, hrunT, hbehT⟩
  rw [hEq] at hrunS
  rw [hrunS] at hrunT
  injection hrunT with hmid
  subst hmid
  rcases hdist with ⟨w, hw⟩
  have hsame : output obs s w = output obs t w := (hbehS w).symm.trans (hbehT w)
  exact hw hsame

theorem observer_policy_retains_distinction
    {n : Nat} {Q Obs R : Type}
    (obs : LocalState n Q → Obs)
    (damage : LocalState n Q → LocalState n Q)
    (observe : LocalState n Q → R)
    (policy : R → List (LocalEvent n Q))
    (S : LocalState n Q → Prop)
    (hrestore : ∀ s : LocalState n Q, S s →
      ObsPolicyRestores obs damage observe policy s)
    {s t : LocalState n Q}
    (hs : S s) (ht : S t)
    (hdist : Distinguishable obs s t) : damage s ≠ damage t := by
  intro hEq
  rcases hrestore s hs with ⟨midS, hrunS, hbehS⟩
  rcases hrestore t ht with ⟨midT, hrunT, hbehT⟩
  rw [hEq] at hrunS
  rw [hrunS] at hrunT
  injection hrunT with hmid
  subst hmid
  rcases hdist with ⟨w, hw⟩
  have hsame : output obs s w = output obs t w := (hbehS w).symm.trans (hbehT w)
  exact hw hsame

end NecessaryFabric.Stage2
