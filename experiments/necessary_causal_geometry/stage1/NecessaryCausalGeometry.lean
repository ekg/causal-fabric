import Mathlib.Data.Fintype.Basic
import Mathlib.Data.Finset.Basic
import Mathlib.Logic.Function.Basic
set_option maxHeartbeats 400000
set_option maxRecDepth 100000
set_option linter.unusedVariables false
namespace NecessaryCausalGeometry.Stage1

variable {S : Type} [Fintype S] [DecidableEq S]
abbrev State (S : Type) := S → Bool
abbrev LocalRule (S : Type) := State S → Bool

def stepAt (f : LocalRule S) (i : S) (x : State S) : State S :=
  fun k => if k = i then f x else x k
def step (rule : S → LocalRule S) (e : S) (x : State S) : State S := stepAt (rule e) e x
def run (rule : S → LocalRule S) : List S → State S → State S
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

theorem op_cone_lower_bound (rule : S → LocalRule S) (deps : S → Finset S)
    (hresp : RespectsDeps rule deps) (w : List S) (x y : State S) (u v : S)
    (hxy : ∀ k, k ≠ u → x k = y k)
    (hdiff : run rule w x v ≠ run rule w y v) :
    ∃ m ≤ w.length, DepPath deps u v m := by
  obtain ⟨a, hxa, m, hm, path⟩ := run_cone_general rule deps hresp w x y v hdiff
  have hau : a = u := by by_contra hne; exact hxa (hxy a hne)
  subst hau; exact ⟨m, hm, path⟩

-- Observer access, operational causal accessibility/distance, geometry notions.
structure Query (S : Type) where
  init : State S
  u : S
  b : Bool
  word : List S
  v : S
def intervene (x : State S) (u : S) (b : Bool) : State S :=
  fun k => if k = u then b else x k
def Query.response (rule : S → LocalRule S) (q : Query S) : Bool :=
  run rule q.word (intervene q.init q.u q.b) q.v
def ObsEquivalent (r1 r2 : S → LocalRule S) (Q : List (Query S)) : Prop :=
  ∀ q ∈ Q, q.response r1 = q.response r2
theorem observer_equiv_refl (rule : S → LocalRule S) (Q : List (Query S)) :
    ObsEquivalent rule rule Q := by intro q hq; rfl
def InterventionDistinguish (rule : S → LocalRule S) (u v : S) (w : List S) : Prop :=
  ∃ init : State S, run rule w (intervene init u false) v ≠ run rule w (intervene init u true) v
def OperationalAccessible (rule : S → LocalRule S) (u v : S) : Prop :=
  ∃ w : List S, InterventionDistinguish rule u v w
def MutualAccessible (rule : S → LocalRule S) (u v : S) : Prop :=
  OperationalAccessible rule u v ∧ OperationalAccessible rule v u
def SharedCausalFabricConnected (rule : S → LocalRule S) : Prop :=
  ∀ u v : S, MutualAccessible rule u v
def SuppliedGeometry (adj : S → S → Bool) (u v : S) : Prop := adj u v = true
def EmergentGeometry (adj : S → S → Bool) (rule : S → LocalRule S) : Prop :=
  ∃ u v : S, adj u v = false ∧ OperationalAccessible rule u v
def RecoverableFrom (Q : List (Query S)) (F : (S → LocalRule S) → Bool) : Prop :=
  ∀ r1 r2 : S → LocalRule S, ObsEquivalent r1 r2 Q → F r1 = F r2
theorem supplied_not_recoverable (Q : List (Query S)) (F : (S → LocalRule S) → Bool)
    (r1 r2 : S → LocalRule S) (hobs : ObsEquivalent r1 r2 Q) (hdiff : F r1 ≠ F r2) :
    ¬ RecoverableFrom Q F := by intro h; exact hdiff (h r1 r2 hobs)
def NecessaryGeometry (Class : (S → LocalRule S) → Prop) (F : (S → LocalRule S) → Bool) : Prop :=
  ∀ rule, Class rule → F rule = true
def relabelRule (pi : S ≃ S) (rule : S → LocalRule S) : S → LocalRule S :=
  fun i x => rule (pi.symm i) (fun k => x (pi k))
def IntrinsicGeometry (F : (S → LocalRule S) → Bool) : Prop :=
  ∀ (pi : S ≃ S) (rule : S → LocalRule S), F (relabelRule pi rule) = F rule

-- Concrete finite computations on states 0..15 and sites 0..3.
def bitN (s i : Nat) : Bool := ((s >>> i) &&& 1) == 1
def setBitN (s i : Nat) (b : Bool) : Nat :=
  if b then s ||| (1 <<< i) else s &&& (15 - (1 <<< i))
def toggleBitN (s i : Nat) : Nat := setBitN s i (!bitN s i)
def pred4 (i : Nat) : Nat := (i + 3) % 4
def copyStep4 (e s : Nat) : Nat := setBitN s e (bitN s (pred4 e))
def localUpdate4 (i s : Nat) : Bool := bitN (copyStep4 i s) i
def essentialDep4 (i j : Nat) : Bool :=
  (List.range 16).any fun s => localUpdate4 i s != localUpdate4 i (toggleBitN s j)
def deadSuppliedAdj (u v : Nat) : Bool :=
  (u = 3 && v = 0) || (u = 0 && v = 1) || (u = 1 && v = 2) ||
  (u = 2 && v = 3) || (u = 0 && v = 3)
def run4 : List Nat → Nat → Nat
  | [], s => s
  | e :: es, s => run4 es (copyStep4 e s)
def wordsLenAtMost2 : List (List Nat) :=
  [[]] ++ (List.range 4).map (fun a => [a]) ++
  (List.range 4).flatMap (fun a => (List.range 4).map (fun b => [a,b]))
def noShortPropagation : Bool :=
  wordsLenAtMost2.all fun w =>
    (List.range 16).all fun s =>
      let x := setBitN s 0 false; let y := setBitN s 0 true
      bitN (run4 w x) 3 == bitN (run4 w y) 3
def witness3Propagation : Bool :=
  (List.range 16).any fun s =>
    let x := setBitN s 0 false; let y := setBitN s 0 true
    bitN (run4 [1,2,3] x) 3 != bitN (run4 [1,2,3] y) 3
theorem dead_edge_operational_separation :
    deadSuppliedAdj 0 3 = true ∧ essentialDep4 3 0 = false ∧ essentialDep4 3 2 = true ∧
    noShortPropagation = true ∧ witness3Propagation = true := by decide

-- Genuine role-equivalence under finite permutations on Fin 4.
def ringAdj4 (i j : Fin 4) : Bool :=
  ((i.val + 1) % 4 = j.val) || ((j.val + 1) % 4 = i.val)
def starAdj4 (i j : Fin 4) : Bool :=
  ((i.val = 0) && (j.val ≠ 0)) || ((j.val = 0) && (i.val ≠ 0))
def funFrom4 (a b c d : Fin 4) : Fin 4 → Fin 4 :=
  fun x => if x.val = 0 then a else if x.val = 1 then b else if x.val = 2 then c else d
def isAutB4 (adj : Fin 4 → Fin 4 → Bool) (pi : Fin 4 → Fin 4) : Bool :=
  (List.finRange 4).all fun x => (List.finRange 4).all fun y =>
    adj x y == adj (pi x) (pi y)
def isBijB4 (pi : Fin 4 → Fin 4) : Bool :=
  (List.finRange 4).all fun y => (List.finRange 4).any fun x => pi x == y
def roleEqB4 (adj : Fin 4 → Fin 4 → Bool) (i j : Fin 4) : Bool :=
  (List.finRange 4).any fun a => (List.finRange 4).any fun b =>
  (List.finRange 4).any fun c => (List.finRange 4).any fun d =>
    let pi := funFrom4 a b c d
    isAutB4 adj pi && isBijB4 pi && pi i == j
theorem ring_star_role_separation :
    roleEqB4 ringAdj4 0 1 = true ∧ roleEqB4 starAdj4 0 1 = false ∧
    roleEqB4 starAdj4 1 2 = true := by decide

-- Finite control predicates computed from transition maps, viable sets, and event words up to length 3.
def staticStep2 (e : Fin 2) (s : Fin 4) : Fin 4 := s
def noisyStep2 (e : Fin 2) (s : Fin 4) : Fin 4 := Fin.ofNat 4 (s.val ^^^ (1 <<< e.val))
def centralStep2 (e : Fin 2) (s : Fin 4) : Fin 4 := Fin.ofNat 4 0
def words2UpTo3 : List (List (Fin 2)) :=
  [[]] ++ (List.finRange 2).map (fun a => [a]) ++
  (List.finRange 2).flatMap (fun a => (List.finRange 2).map (fun b => [a,b])) ++
  (List.finRange 2).flatMap (fun a => (List.finRange 2).flatMap (fun b =>
    (List.finRange 2).map (fun c => [a,b,c])))
def run2 (f : Fin 2 → Fin 4 → Fin 4) (w : List (Fin 2)) (s : Fin 4) : Fin 4 :=
  w.foldl (fun x e => f e x) s
def reach2 (f : Fin 2 → Fin 4 → Fin 4) (s : Fin 4) : List (Fin 4) :=
  words2UpTo3.map (fun w => run2 f w s)
def flip2 (s : Fin 4) (i : Fin 2) : Fin 4 := Fin.ofNat 4 (s.val ^^^ (1 <<< i.val))
def persistent2 (f : Fin 2 → Fin 4 → Fin 4) (s : Fin 4) (V : List (Fin 4)) : Bool :=
  (reach2 f s).all (fun x => V.contains x)
def generative2 (f : Fin 2 → Fin 4 → Fin 4) (s : Fin 4) (V : List (Fin 4)) : Bool :=
  (reach2 f s).any (fun x => x != s && V.contains x)
def repairable2 (f : Fin 2 → Fin 4 → Fin 4) (s : Fin 4) (V : List (Fin 4)) : Bool :=
  (List.finRange 2).all fun i =>
    (reach2 f (flip2 s i)).any (fun x => V.contains x)
theorem finite_catalog_controls :
    persistent2 staticStep2 0 [0] = true ∧ generative2 staticStep2 0 [0] = false ∧
    repairable2 staticStep2 0 [0] = false ∧
    persistent2 noisyStep2 0 [0] = false ∧ repairable2 noisyStep2 0 [0] = true ∧
    persistent2 centralStep2 0 [0] = true ∧ generative2 centralStep2 0 [0] = false ∧
    repairable2 centralStep2 0 [0] = true := by decide

#print axioms NecessaryCausalGeometry.Stage1.op_cone_lower_bound
#print axioms NecessaryCausalGeometry.Stage1.observer_equiv_refl
#print axioms NecessaryCausalGeometry.Stage1.supplied_not_recoverable
#print axioms NecessaryCausalGeometry.Stage1.dead_edge_operational_separation
#print axioms NecessaryCausalGeometry.Stage1.ring_star_role_separation
#print axioms NecessaryCausalGeometry.Stage1.finite_catalog_controls
end NecessaryCausalGeometry.Stage1
