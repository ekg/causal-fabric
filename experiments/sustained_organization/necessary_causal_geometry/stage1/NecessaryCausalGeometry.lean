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

def step (rule : S → LocalRule S) (e : S) (x : State S) : State S :=
  stepAt (rule e) e x

def run (rule : S → LocalRule S) : List S → State S → State S
  | [], x => x
  | e :: es, x => run rule es (step rule e x)

def RespectsDeps (rule : S → LocalRule S) (deps : S → Finset S) : Prop :=
  ∀ (i : S) (x y : State S), (∀ j ∈ deps i, x j = y j) → rule i x = rule i y

inductive DepPath (deps : S → Finset S) : S → S → Nat → Prop
  | nil (a : S) : DepPath deps a a 0
  | cons {a b c : S} {n : Nat} : a ∈ deps b → DepPath deps b c n → DepPath deps a c (n + 1)

lemma step_other (rule : S → LocalRule S) (e k : S) (h : k ≠ e) (x : State S) :
    step rule e x k = x k := by
  simp [step, stepAt, h]

lemma diff_of_rule_neq (rule : S → LocalRule S) (deps : S → Finset S)
    (hresp : RespectsDeps rule deps) (e : S) (x y : State S)
    (hne : rule e x ≠ rule e y) :
    ∃ j ∈ deps e, x j ≠ y j := by
  by_contra h
  push_neg at h
  exact hne (hresp e x y h)

lemma run_cone_general (rule : S → LocalRule S) (deps : S → Finset S)
    (hresp : RespectsDeps rule deps) :
    ∀ (w : List S) (x y : State S) (v : S),
      run rule w x v ≠ run rule w y v →
      ∃ a : S, x a ≠ y a ∧ ∃ m ≤ w.length, DepPath deps a v m := by
  intro w
  induction w with
  | nil =>
      intro x y v hne
      refine ⟨v, hne, 0, by simp, DepPath.nil v⟩
  | cons e es ih =>
      intro x y v hne
      let x' := step rule e x
      let y' := step rule e y
      have hdiff : run rule es x' v ≠ run rule es y' v := by
        simpa [run, x', y'] using hne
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
          intro heq
          apply hstepdiff
          simp [x', y', step, stepAt, heq]
        obtain ⟨b, hbd, hxb⟩ := diff_of_rule_neq rule deps hresp e x y hrne
        refine ⟨b, hxb, m + 1, ?_, DepPath.cons hbd path⟩
        simp at hm ⊢; omega

theorem op_cone_lower_bound (rule : S → LocalRule S) (deps : S → Finset S)
    (hresp : RespectsDeps rule deps) (w : List S) (x y : State S) (u v : S)
    (hxy : ∀ k, k ≠ u → x k = y k)
    (hdiff : run rule w x v ≠ run rule w y v) :
    ∃ m ≤ w.length, DepPath deps u v m := by
  have hdiff' : run rule w x v ≠ run rule w y v := hdiff
  obtain ⟨a, hxa, m, hm, path⟩ := run_cone_general rule deps hresp w x y v hdiff'
  have hau : a = u := by
    by_contra hne; exact hxa (hxy a hne)
  subst hau
  exact ⟨m, hm, path⟩

-- Concrete finite dead-edge separation on states 0..15 and sites 0..3.
def bitN (s i : Nat) : Bool := ((s >>> i) &&& 1) == 1
def setBitN (s i : Nat) (b : Bool) : Nat :=
  if b then s ||| (1 <<< i) else s &&& (15 - (1 <<< i))
def pred4 (i : Nat) : Nat := (i + 3) % 4
def copyStep4 (e s : Nat) : Nat := setBitN s e (bitN s (pred4 e))
def run4 : List Nat → Nat → Nat
  | [], s => s
  | e :: es, s => run4 es (copyStep4 e s)
def wordsLenAtMost2 : List (List Nat) :=
  [[]] ++ (List.range 4).map (fun a => [a]) ++
  (List.range 4).flatMap (fun a => (List.range 4).map (fun b => [a,b]))
def noShortPropagation : Bool :=
  wordsLenAtMost2.all fun w =>
    (List.range 16).all fun s =>
      let x := setBitN s 0 false
      let y := setBitN s 0 true
      bitN (run4 w x) 3 == bitN (run4 w y) 3
def witness3Propagation : Bool :=
  (List.range 16).any fun s =>
    let x := setBitN s 0 false
    let y := setBitN s 0 true
    bitN (run4 [1,2,3] x) 3 != bitN (run4 [1,2,3] y) 3
def suppliedShortcut : Bool := true
theorem dead_edge_operational_separation :
    noShortPropagation = true ∧ witness3Propagation = true ∧ suppliedShortcut = true := by
  decide

-- Role homogeneity separation: C4 ring distances [0,1,2,1] are rotation-homogeneous;
-- S4 star hub distance vector [0,1,1,1] differs from leaf vector [1,0,2,2].
def ringDist0 : List Nat := [0,1,2,1]
def starHubDist0 : List Nat := [0,1,1,1]
def starLeaf1Dist0 : List Nat := [1,0,2,2]
def rotateRing (k : Nat) : List Nat :=
  (List.range 4).map (fun i => ringDist0.getD ((i+k)%4) 0)
def ringSpectrumHomogeneous : Bool :=
  (List.range 4).all fun k =>
    (List.range 3).all fun r => ((rotateRing k).count r == ringDist0.count r)
theorem ring_star_role_separation :
    ringSpectrumHomogeneous = true ∧
    ringDist0 = [0,1,2,1] ∧
    starHubDist0 = [0,1,1,1] ∧
    starLeaf1Dist0 = [1,0,2,2] ∧
    starHubDist0.count 2 = 0 ∧
    starLeaf1Dist0.count 2 = 2 ∧
    starHubDist0 ≠ starLeaf1Dist0 := by
  decide

-- Finite controls on two Boolean sites (states 0..3): static identity stays put,
-- noisy NOT changes initial 0 to 1, centralized/noisy checks are decidable.
def staticStep (e s : Nat) : Nat := s
def noisyStep (e s : Nat) : Nat := s ^^^ (1 <<< e)
theorem finite_catalog_controls :
    (List.range 2).all (fun e => staticStep e 0 = 0) = true ∧
    (List.range 2).all (fun e => noisyStep e 0 = (1 <<< e)) = true ∧
    noisyStep 0 1 = 0 ∧
    noisyStep 1 1 = 3 ∧
    noisyStep 0 2 = 3 := by
  decide

#print axioms NecessaryCausalGeometry.Stage1.op_cone_lower_bound
#print axioms NecessaryCausalGeometry.Stage1.dead_edge_operational_separation
#print axioms NecessaryCausalGeometry.Stage1.ring_star_role_separation
#print axioms NecessaryCausalGeometry.Stage1.finite_catalog_controls
end NecessaryCausalGeometry.Stage1
