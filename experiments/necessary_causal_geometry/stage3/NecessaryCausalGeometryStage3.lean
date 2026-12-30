import Mathlib.Data.Fintype.Basic
import Mathlib.Data.Finset.Basic
import Mathlib.Logic.Function.Basic
set_option maxHeartbeats 400000
set_option maxRecDepth 100000
set_option linter.unusedVariables false
namespace NecessaryCausalGeometry.Stage3
open Classical

variable {S : Type} [Fintype S] [DecidableEq S]
abbrev State (S : Type) := S → Bool
abbrev LocalRule (S : Type) := State S → Bool
def intervene (x : State S) (u : S) (b : Bool) : State S := fun k => if k = u then b else x k
def stepAt (f : LocalRule S) (i : S) (x : State S) : State S := fun k => if k = i then f x else x k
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

-- Arbitrary observer equivalence and arbitrary role maps.
structure Query (S : Type) where
  init : State S
  u : S
  b : Bool
  word : List S
  v : S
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
def HasDistWord (rule : S → LocalRule S) (u v : S) (n : Nat) : Prop :=
  ∃ w : List S, w.length = n ∧ InterventionDistinguish rule u v w
noncomputable def opDist (rule : S → LocalRule S) (u v : S) : Option Nat :=
  if h : ∃ n, HasDistWord rule u v n then some (Nat.find h) else none
lemma opDist_some_iff (rule : S → LocalRule S) (u v : S) (d : Nat)
    (h : opDist rule u v = some d) : HasDistWord rule u v d ∧ ∀ n, HasDistWord rule u v n → d ≤ n := by
  unfold opDist at h
  split at h
  · rename_i hex
    have hd : Nat.find hex = d := by injection h
    rw [← hd]; exact ⟨Nat.find_spec hex, fun n hn => Nat.find_min' hex hn⟩
  · contradiction
def RecoverableFrom (Q : List (Query S)) (F : (S → LocalRule S) → Bool) : Prop :=
  ∀ r1 r2 : S → LocalRule S, ObsEquivalent r1 r2 Q → F r1 = F r2
theorem supplied_not_recoverable (Q : List (Query S)) (F : (S → LocalRule S) → Bool)
    (r1 r2 : S → LocalRule S) (hobs : ObsEquivalent r1 r2 Q) (hdiff : F r1 ≠ F r2) :
    ¬ RecoverableFrom Q F := by intro h; exact hdiff (h r1 r2 hobs)

theorem op_distance_lower_bound (rule : S → LocalRule S) (deps : S → Finset S)
    (hresp : RespectsDeps rule deps) (u v : S) (d : Nat)
    (hod : opDist rule u v = some d) :
    ∃ m ≤ d, DepPath deps u v m := by
  obtain ⟨hd, _⟩ := opDist_some_iff rule u v d hod
  obtain ⟨w, hlen, init, hne⟩ := hd
  have hxy : ∀ k, k ≠ u → intervene init u false k = intervene init u true k := by
    intro k hk; simp [intervene, hk]
  have hcone := run_cone_general rule deps hresp w (intervene init u false) (intervene init u true) v hne
  obtain ⟨a, hxa, m, hm, path⟩ := hcone
  have hau : a = u := by by_contra hne'; exact hxa (by simp [intervene, hne'])
  subst hau
  exact ⟨m, by omega, path⟩

theorem no_dep_path_no_operational_access (rule : S → LocalRule S) (deps : S → Finset S)
    (hresp : RespectsDeps rule deps) (u v : S)
    (hnopath : ∀ m, ¬ DepPath deps u v m) : ¬ OperationalAccessible rule u v := by
  intro hacc
  obtain ⟨w, init, hne⟩ := hacc
  have hxy : ∀ k, k ≠ u → intervene init u false k = intervene init u true k := by
    intro k hk; simp [intervene, hk]
  have hcone := run_cone_general rule deps hresp w (intervene init u false) (intervene init u true) v hne
  obtain ⟨a, hxa, m, hm, path⟩ := hcone
  have hau : a = u := by by_contra hne'; exact hxa (by simp [intervene, hne'])
  exact hnopath m (by simpa [hau] using path)

-- Arbitrary role automorphisms under Equiv.Perm S.
def permState (pi : S ≃ S) (x : State S) : State S := fun k => x (pi.symm k)
def ruleAut (rule : S → LocalRule S) (pi : S ≃ S) : Prop :=
  ∀ i x, rule (pi i) (permState pi x) = rule i x
lemma permState_injective (pi : S ≃ S) : Function.Injective (permState pi) := by
  intro x y h; funext k; have hk := congrFun h (pi k); simpa [permState] using hk
lemma step_perm (rule : S → LocalRule S) (pi : S ≃ S) (h : ruleAut rule pi) (i : S) (x : State S) :
    step rule (pi i) (permState pi x) = permState pi (step rule i x) := by
  funext k
  by_cases hk : k = pi i
  · subst hk; simp [step, stepAt, permState, h i x]
  · simp [step, stepAt, permState, hk, pi.symm_apply_eq]
lemma run_perm (rule : S → LocalRule S) (pi : S ≃ S) (h : ruleAut rule pi) :
    ∀ (w : List S) (x : State S),
      run rule (w.map pi) (permState pi x) = permState pi (run rule w x) := by
  intro w; induction w with
  | nil => intro x; simp [run]
  | cons a as ih =>
      intro x; simp [run, step_perm rule pi h a x, ih (step rule a x)]
lemma intervene_perm (pi : S ≃ S) (x : State S) (u : S) (b : Bool) :
    permState pi (intervene x u b) = intervene (permState pi x) (pi u) b := by
  funext k; by_cases hk : k = pi u
  · subst hk; simp [permState, intervene]
  · simp [permState, intervene, hk, pi.symm_apply_eq]
lemma ruleAut_symm (rule : S → LocalRule S) (pi : S ≃ S) (h : ruleAut rule pi) :
    ruleAut rule pi.symm := by
  intro i x
  have h1 := h (pi.symm i) (permState pi.symm x)
  have hperm : permState pi (permState pi.symm x) = x := by funext k; simp [permState]
  simpa [hperm] using h1.symm
lemma operational_accessible_role_invariant (rule : S → LocalRule S) (pi : S ≃ S) (h : ruleAut rule pi) (u v : S) :
    OperationalAccessible rule (pi u) (pi v) ↔ OperationalAccessible rule u v := by
  constructor
  · intro hacc
    obtain ⟨w, init, hne⟩ := hacc
    have hsym := ruleAut_symm rule pi h
    refine ⟨w.map pi.symm, permState pi.symm init, ?_⟩
    have h0 : run rule (w.map pi.symm) (intervene (permState pi.symm init) u false) =
        permState pi.symm (run rule w (intervene init (pi u) false)) := by
      have hi : intervene (permState pi.symm init) u false =
          permState pi.symm (intervene init (pi u) false) := by
        simpa using (intervene_perm pi.symm init (pi u) false).symm
      rw [hi]
      exact run_perm rule pi.symm hsym w (intervene init (pi u) false)
    have h1 : run rule (w.map pi.symm) (intervene (permState pi.symm init) u true) =
        permState pi.symm (run rule w (intervene init (pi u) true)) := by
      have hi : intervene (permState pi.symm init) u true =
          permState pi.symm (intervene init (pi u) true) := by
        simpa using (intervene_perm pi.symm init (pi u) true).symm
      rw [hi]
      exact run_perm rule pi.symm hsym w (intervene init (pi u) true)
    intro heq
    have h0v := congrFun h0 v
    have h1v := congrFun h1 v
    rw [h0v, h1v] at heq
    have hraw : run rule w (intervene init (pi u) false) (pi v) =
        run rule w (intervene init (pi u) true) (pi v) := by
      simpa [permState] using heq
    exact hne hraw
  · intro hacc
    obtain ⟨w, init, hne⟩ := hacc
    refine ⟨w.map pi, permState pi init, ?_⟩
    have h0 : run rule (w.map pi) (intervene (permState pi init) (pi u) false) =
        permState pi (run rule w (intervene init u false)) := by
      have hi : intervene (permState pi init) (pi u) false =
          permState pi (intervene init u false) := (intervene_perm pi init u false).symm
      rw [hi]
      exact run_perm rule pi h w (intervene init u false)
    have h1 : run rule (w.map pi) (intervene (permState pi init) (pi u) true) =
        permState pi (run rule w (intervene init u true)) := by
      have hi : intervene (permState pi init) (pi u) true =
          permState pi (intervene init u true) := (intervene_perm pi init u true).symm
      rw [hi]
      exact run_perm rule pi h w (intervene init u true)
    intro heq
    have hv0 := congrFun h0 (pi v)
    have hv1 := congrFun h1 (pi v)
    rw [hv0, hv1] at heq
    have hraw : run rule w (intervene init u false) v =
        run rule w (intervene init u true) v := by
      simpa [permState] using heq
    exact hne hraw
theorem op_cone_lower_bound (rule : S → LocalRule S) (deps : S → Finset S)
    (hresp : RespectsDeps rule deps) (w : List S) (x y : State S) (u v : S)
    (hxy : ∀ k, k ≠ u → x k = y k)
    (hdiff : run rule w x v ≠ run rule w y v) :
    ∃ m ≤ w.length, DepPath deps u v m := by
  obtain ⟨a, hxa, m, hm, path⟩ := run_cone_general rule deps hresp w x y v hdiff
  have hau : a = u := by by_contra hne; exact hxa (hxy a hne)
  subst hau; exact ⟨m, hm, path⟩


-- Supplied graph shortest-path distance and an all-n quantitative separation
-- theorem between a supplied edge and operational distance.
inductive SupPath (adj : S → S → Prop) : S → S → Nat → Prop
  | nil (a : S) : SupPath adj a a 0
  | cons {a b c : S} {n : Nat} : adj a b → SupPath adj b c n → SupPath adj a c (n + 1)

noncomputable def supDist (adj : S → S → Prop) (u v : S) : Option Nat :=
  if h : ∃ n, SupPath adj u v n then some (Nat.find h) else none

lemma SupPath.zero_eq (adj : S → S → Prop) {u v : S} (h : SupPath adj u v 0) : u = v := by
  cases h; rfl

lemma supDist_edge_one (adj : S → S → Prop) {u v : S} (huv : adj u v) (hne : u ≠ v) :
    supDist adj u v = some 1 := by
  have hex : ∃ n, SupPath adj u v n := ⟨1, SupPath.cons huv (SupPath.nil v)⟩
  unfold supDist
  rw [dif_pos hex]
  congr 1
  have hle : Nat.find hex ≤ 1 := Nat.find_min' hex (show SupPath adj u v 1 from SupPath.cons huv (SupPath.nil v))
  have hne0 : Nat.find hex ≠ 0 := by
    intro h0
    have hspec := Nat.find_spec hex
    rw [h0] at hspec
    exact hne (SupPath.zero_eq adj hspec)
  omega

theorem supplied_graph_quantitative_gap (rule : S → LocalRule S) (deps : S → Finset S)
    (hresp : RespectsDeps rule deps) (adj : S → S → Prop) (u v : S) (k d : Nat)
    (huv : adj u v) (hne : u ≠ v) (hk : 1 ≤ k)
    (hshort : ∀ m < k, ¬ DepPath deps u v m) (hod : opDist rule u v = some d) :
    supDist adj u v = some 1 ∧ k ≤ d ∧ 1 + (k - 1) ≤ d := by
  obtain ⟨m, hm, path⟩ := op_distance_lower_bound rule deps hresp u v d hod
  have hkd : k ≤ d := by
    by_contra hlt
    have hdk : d < k := by omega
    exact hshort m (by omega) path
  refine ⟨supDist_edge_one adj huv hne, hkd, ?_⟩
  omega

-- Genuine unbounded-class nonrecoverability theorem on an infinite chain of
-- one-site defect rules over Nat, with explicit unboundedness of the defect
-- location parameter. Queries are finite lists, so a defect beyond every site
-- occurring in any word is observationally invisible while a feature differs.
abbrev StateNat := Nat → Bool
abbrev LocalRuleNat := StateNat → Bool
def interveneNat (x : StateNat) (u : Nat) (b : Bool) : StateNat :=
  fun k => if k = u then b else x k
def stepAtNat (f : LocalRuleNat) (i : Nat) (x : StateNat) : StateNat :=
  fun k => if k = i then f x else x k
def stepNat (rule : Nat → LocalRuleNat) (e : Nat) (x : StateNat) : StateNat :=
  stepAtNat (rule e) e x
def runNat (rule : Nat → LocalRuleNat) : List Nat → StateNat → StateNat
  | [], x => x
  | e :: es, x => runNat rule es (stepNat rule e x)
def identRuleNat (i : Nat) (x : StateNat) : Bool := x i
def defectRuleNat (m : Nat) (i : Nat) (x : StateNat) : Bool :=
  if i = m then !(x i) else x i

def ClassNat (rule : Nat → LocalRuleNat) : Prop :=
  rule = identRuleNat ∨ ∃ m, rule = defectRuleNat m

structure QueryNat where
  init : StateNat
  u : Nat
  b : Bool
  word : List Nat
  v : Nat

def QueryNat.response (rule : Nat → LocalRuleNat) (q : QueryNat) : Bool :=
  runNat rule q.word (interveneNat q.init q.u q.b) q.v

def ObsEquivalentNat (r1 r2 : Nat → LocalRuleNat) (Q : List QueryNat) : Prop :=
  ∀ q ∈ Q, q.response r1 = q.response r2

def HasNonIdentityNat (rule : Nat → LocalRuleNat) : Prop :=
  ∃ i x, rule i x ≠ x i

def FeatureRecoverableNat (Q : List QueryNat) : Prop :=
  ∀ r1 r2 : Nat → LocalRuleNat, ClassNat r1 → ClassNat r2 →
    ObsEquivalentNat r1 r2 Q → (HasNonIdentityNat r1 ↔ HasNonIdentityNat r2)

lemma step_ident (e : Nat) (x : StateNat) : stepNat identRuleNat e x = x := by
  funext k
  by_cases h : k = e <;> simp [stepNat, stepAtNat, identRuleNat, h]

lemma run_ident (w : List Nat) (x : StateNat) : runNat identRuleNat w x = x := by
  induction w with
  | nil => rfl
  | cons e es ih => simp [runNat, step_ident, ih]

lemma step_defect_off {m e : Nat} (h : e ≠ m) (x : StateNat) :
    stepNat (defectRuleNat m) e x = x := by
  funext k
  by_cases hk : k = e
  · subst hk; simp [stepNat, stepAtNat, defectRuleNat, h]
  · simp [stepNat, stepAtNat, defectRuleNat, hk]

lemma run_defect_off {m : Nat} (w : List Nat) (x : StateNat) (h : m ∉ w) :
    runNat (defectRuleNat m) w x = x := by
  induction w with
  | nil => rfl
  | cons e es ih =>
      have he : e ≠ m := fun hh => h (by simp [hh])
      have hnot : m ∉ es := fun hh => h (by simp [hh])
      simp [runNat, step_defect_off he, ih hnot]

def queryWordSites : List QueryNat → List Nat
  | [] => []
  | q :: qs => q.word ++ queryWordSites qs

lemma mem_queryWordSites_of_mem {Q : List QueryNat} {q : QueryNat} {e : Nat}
    (hq : q ∈ Q) (he : e ∈ q.word) : e ∈ queryWordSites Q := by
  induction Q with
  | nil => cases hq
  | cons q0 qs ih =>
      rcases List.mem_cons.mp hq with rfl | hq'
      · simp [queryWordSites, he]
      · have := ih hq'
        simp [queryWordSites, this]

lemma mem_le_sum (l : List Nat) {a : Nat} (h : a ∈ l) : a ≤ l.sum := by
  induction l with
  | nil => cases h
  | cons x xs ih =>
      simp at h ⊢
      rcases h with rfl | hx
      · omega
      · have := ih hx; omega

lemma response_ident (q : QueryNat) :
    q.response identRuleNat = interveneNat q.init q.u q.b q.v := by
  simp [QueryNat.response, run_ident]

lemma response_defect_off (m : Nat) (q : QueryNat) (h : m ∉ q.word) :
    q.response (defectRuleNat m) = interveneNat q.init q.u q.b q.v := by
  simp [QueryNat.response, run_defect_off q.word (interveneNat q.init q.u q.b) h]

theorem unbounded_class_nonrecoverability (Q : List QueryNat) :
    (∀ N, ∃ r : Nat → LocalRuleNat, ClassNat r ∧ ∃ m ≥ N, r = defectRuleNat m) ∧
      ¬ FeatureRecoverableNat Q := by
  constructor
  · intro N
    exact ⟨defectRuleNat (N + 1), Or.inr ⟨N + 1, rfl⟩, N + 1, by omega, rfl⟩
  · intro hrec
    let m := (queryWordSites Q).sum + 1
    have hnotin : m ∉ queryWordSites Q := by
      intro hmem
      have hle : m ≤ (queryWordSites Q).sum := mem_le_sum (queryWordSites Q) hmem
      omega
    have hobs : ObsEquivalentNat identRuleNat (defectRuleNat m) Q := by
      intro q hq
      have hw : m ∉ q.word := by
        intro hmem
        exact hnotin (mem_queryWordSites_of_mem hq hmem)
      rw [response_ident, response_defect_off m q hw]
    have hiff := hrec identRuleNat (defectRuleNat m) (Or.inl rfl) (Or.inr ⟨m, rfl⟩) hobs
    have hfeat1 : ¬ HasNonIdentityNat identRuleNat := by
      intro h; rcases h with ⟨i, x, hne⟩; exact hne rfl
    have hfeat2 : HasNonIdentityNat (defectRuleNat m) := by
      refine ⟨m, fun _ => false, ?_⟩
      simp [defectRuleNat]
    exact hfeat1 (hiff.mpr hfeat2)

#print axioms NecessaryCausalGeometry.Stage3.op_distance_lower_bound
#print axioms NecessaryCausalGeometry.Stage3.supplied_graph_quantitative_gap
#print axioms NecessaryCausalGeometry.Stage3.no_dep_path_no_operational_access
#print axioms NecessaryCausalGeometry.Stage3.unbounded_class_nonrecoverability
#print axioms NecessaryCausalGeometry.Stage3.operational_accessible_role_invariant
end NecessaryCausalGeometry.Stage3
