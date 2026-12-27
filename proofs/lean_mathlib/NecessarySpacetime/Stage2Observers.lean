import Mathlib

set_option maxRecDepth 20000
set_option maxHeartbeats 2000000

/-! # Stage-2 observer obstruction and tight local predecessor threshold -/

namespace NecessarySpacetime
namespace Stage2

abbrev E := Fin 3
abbrev A := Fin 2

def label (e : E) : A := if e.val = 2 then 1 else 0
def chainRel (a b : E) : Bool := decide (a.val < b.val)
def forkRel (a b : E) : Bool :=
  (a.val = 0 && b.val = 2) || (a.val = 1 && b.val = 2)

def perms : List (List E) :=
  [[(0 : E), 1, 2], [0, 2, 1], [1, 0, 2], [1, 2, 0], [2, 0, 1], [2, 1, 0]]

def isLinExt (R : E → E → Bool) (l : List E) : Bool :=
  l.length == 3 &&
  (List.finRange 3).all (fun e => l.contains e) &&
  (List.finRange 3).all (fun a =>
    (List.finRange 3).all (fun b => !R a b || l.idxOf a < l.idxOf b))

def langOf (R : E → E → Bool) : Finset (List A) :=
  ((perms.filter (isLinExt R)).map (fun l => l.map label)).toFinset

def predsOf (R : E → E → Bool) (e : E) : List E :=
  (List.finRange 3).filter (fun p =>
    R p e && !((List.finRange 3).any (fun q => R p q && R q e)))

def localViewCap (R : E → E → Bool) (cap : Nat) : List (List A) :=
  [((predsOf R (2 : E)).map label).take cap]

theorem chain_fork_same_language : langOf chainRel = langOf forkRel := by
  decide

theorem cap1_equal : localViewCap chainRel 1 = localViewCap forkRel 1 := by
  decide

theorem cap2_distinct : localViewCap chainRel 2 ≠ localViewCap forkRel 2 := by
  decide

theorem factors_through_language_obstruction {W L O : Type*}
    (lang : W → L) (obs : W → O)
    (h : ∃ g : L → O, ∀ w, obs w = g (lang w)) :
    ∀ w1 w2, lang w1 = lang w2 → obs w1 = obs w2 := by
  rcases h with ⟨g, hg⟩
  intro w1 w2 hlang
  rw [hg w1, hg w2, hlang]

theorem threshold_witness_and_obstruction :
    langOf chainRel = langOf forkRel ∧
    localViewCap chainRel 1 = localViewCap forkRel 1 ∧
    localViewCap chainRel 2 ≠ localViewCap forkRel 2 :=
  ⟨chain_fork_same_language, cap1_equal, cap2_distinct⟩

end Stage2
end NecessarySpacetime

#print axioms NecessarySpacetime.Stage2.factors_through_language_obstruction
#print axioms NecessarySpacetime.Stage2.threshold_witness_and_obstruction
