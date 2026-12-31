/-!
  Necessary Fabric Stage 3 — history-policy boundary theorem.

  Extends Stage-2 policy-class formalization to a deterministic policy that
  may use both pre-damage and post-damage observations in its observation
  history.  If two states have the same pre-damage observation and the same
  damaged state, the policy chooses the same repair word for both; if that
  policy behaviorally restores both, it contradicts behavioral distinguishability.
-/

namespace NecessaryFabric.Stage3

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

/-- Observation history consists of the pre-damage observation followed by the
    damaged-state observation; the policy returns one repair word. -/
def HistoryPolicyRestores {n : Nat} {Q Obs : Type} (obs : LocalState n Q → Obs)
    (damage : LocalState n Q → LocalState n Q)
    (policy : List Obs → List (LocalEvent n Q))
    (s : LocalState n Q) : Prop :=
  Restores obs damage (policy [obs s, obs (damage s)]) s

theorem history_policy_collapsed_prefix_cannot_restore_distinguishable
    {n : Nat} {Q Obs : Type}
    (obs : LocalState n Q → Obs)
    (damage : LocalState n Q → LocalState n Q)
    (policy : List Obs → List (LocalEvent n Q))
    (S : LocalState n Q → Prop)
    (hrestore : ∀ s : LocalState n Q, S s → HistoryPolicyRestores obs damage policy s)
    {s t : LocalState n Q}
    (hs : S s) (ht : S t)
    (hpre : obs s = obs t)
    (hdmg : damage s = damage t)
    (hdist : Distinguishable obs s t) : False := by
  rcases hrestore s hs with ⟨midS, hrunS, hbehS⟩
  rcases hrestore t ht with ⟨midT, hrunT, hbehT⟩
  rw [hpre] at hrunS
  rw [hdmg] at hrunS
  rw [hrunS] at hrunT
  injection hrunT with hmid
  subst hmid
  rcases hdist with ⟨w, hw⟩
  have hsame : output obs s w = output obs t w := (hbehS w).symm.trans (hbehT w)
  exact hw hsame

end NecessaryFabric.Stage3
