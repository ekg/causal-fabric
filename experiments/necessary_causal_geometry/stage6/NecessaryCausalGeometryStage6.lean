import Mathlib.Data.Fintype.Basic
import Mathlib.Data.Finset.Basic
import Mathlib.Data.Finset.Card
import Mathlib.Data.Fintype.Card
import Mathlib.Data.Fintype.Prod
import Mathlib.Data.Fintype.Pi
import Mathlib.Data.Fintype.BigOperators
import Mathlib.Algebra.Order.BigOperators.Group.Finset
set_option maxHeartbeats 500000
set_option maxRecDepth 100000
set_option linter.unusedVariables false
namespace NecessaryCausalGeometry.Stage6
open Classical

section StructuralCriterion
variable {S : Type} [DecidableEq S]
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

/-- Declared broad single-input local fragment: rules depend essentially on at most
one external site (no self dependency), and respect that dependency set. -/
structure SingleInputFragment (deps : S → Finset S) (rule : S → LocalRule S) : Prop where
  no_self : ∀ i a, a ∈ deps i → a ≠ i
  card_le_one : ∀ i, (deps i).card ≤ 1
  respects : RespectsDeps rule deps
  essential : ∀ i a, a ∈ deps i → ∃ x y : State S,
    (∀ k, k ≠ a → x k = y k) ∧ x a ≠ y a ∧ rule i x ≠ rule i y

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

lemma single_dep_eq (hFrag : SingleInputFragment deps rule) {i a : S} (ha : a ∈ deps i) :
    deps i = {a} := by
  have hsub : deps i ⊆ {a} := by
    intro b hb
    have hcard := hFrag.card_le_one i
    have hsubset : ({a, b} : Finset S) ⊆ deps i := by
      intro x hx
      simp at hx
      rcases hx with rfl | rfl <;> assumption
    have h1 : ({a, b} : Finset S).card ≤ (deps i).card := Finset.card_le_card hsubset
    have h2 : ({a, b} : Finset S).card ≤ 1 := le_trans h1 hcard
    by_cases hab : b = a
    · simp [hab]
    · exfalso
      have huniq := Finset.card_le_one.mp h2
      exact hab (huniq b (by simp) a (by simp))
  exact Finset.Subset.antisymm hsub (by simp [ha])

lemma unary_depends_only (hFrag : SingleInputFragment deps rule) {i a : S} (ha : a ∈ deps i) :
    ∀ x y : State S, x a = y a → rule i x = rule i y := by
  intro x y hxy
  apply hFrag.respects i x y
  intro j hj
  have hd := single_dep_eq hFrag ha
  rw [hd] at hj; simp at hj; subst hj; exact hxy

lemma unary_flip (hFrag : SingleInputFragment deps rule) {i a : S} (ha : a ∈ deps i) :
    ∀ x y : State S, x a ≠ y a → rule i x ≠ rule i y := by
  have honly := unary_depends_only hFrag ha
  obtain ⟨x0, y0, hsame, hdiff, hfne⟩ := hFrag.essential i a ha
  have hft : rule i (Function.update x0 a false) ≠ rule i (Function.update x0 a true) := by
    cases hxa : x0 a <;> cases hya : y0 a
    · exact (hdiff (by simp [hxa, hya])).elim
    · have hx0 : x0 = Function.update x0 a false := by
        funext k
        by_cases hk : k = a
        · subst hk; simpa using hxa
        · simp [Function.update, hk]
      have hy0 : y0 = Function.update x0 a true := by
        funext k
        by_cases hk : k = a
        · subst hk; simpa using hya
        · have hk' : x0 k = y0 k := hsame k hk
          simp [Function.update, hk, hk']
      rw [← hx0, ← hy0]; exact hfne
    · have hx0 : x0 = Function.update x0 a true := by
        funext k
        by_cases hk : k = a
        · subst hk; simpa using hxa
        · simp [Function.update, hk]
      have hy0 : y0 = Function.update x0 a false := by
        funext k
        by_cases hk : k = a
        · subst hk; simpa using hya
        · have hk' : x0 k = y0 k := hsame k hk
          simp [Function.update, hk, hk']
      rw [← hx0, ← hy0]; exact hfne.symm
    · exact (hdiff (by simp [hxa, hya])).elim
  intro x y hxy
  have hxval : rule i x = rule i (Function.update x0 a (x a)) := by
    apply honly; simp
  have hyval : rule i y = rule i (Function.update x0 a (y a)) := by
    apply honly; simp
  rw [hxval, hyval]
  cases hxa : x a <;> cases hya : y a
  · exact (hxy (by simp [hxa, hya])).elim
  · simpa [hxa, hya] using hft
  · simpa [hxa, hya] using hft.symm
  · exact (hxy (by simp [hxa, hya])).elim

lemma run_path_word_exists (hFrag : SingleInputFragment deps rule) :
    ∀ {u v : S} {k : Nat} (path : DepPath deps u v k) (x y : State S),
      x u ≠ y u →
      ∃ w : List S, w.length = k ∧ run rule w x v ≠ run rule w y v := by
  intro u v k path
  induction path with
  | nil a =>
      intro x y hxy
      exact ⟨[], rfl, by simpa [run] using hxy⟩
  | @cons a b c n hpath rest ih =>
      intro x y hxy
      have hbdiff : step rule b x b ≠ step rule b y b := by
        simp [step, stepAt]
        exact unary_flip hFrag hpath x y hxy
      obtain ⟨w, hlen, hdiff⟩ := ih (step rule b x) (step rule b y) hbdiff
      refine ⟨b :: w, by simp [hlen], ?_⟩
      simpa [run] using hdiff

noncomputable def x0 (u : S) : State S := fun _ => false
noncomputable def y0 (u : S) : State S := fun k => if k = u then true else false
lemma x0_y0_diff_only (u : S) : x0 u u ≠ y0 u u ∧ ∀ k, k ≠ u → x0 u k = y0 u k := by
  constructor
  · simp [x0, y0]
  · intro k hk; simp [x0, y0, hk]

def HasOpLen (rule : S → LocalRule S) (u v : S) (k : Nat) : Prop :=
  ∃ w : List S, w.length = k ∧ run rule w (x0 u) v ≠ run rule w (y0 u) v
noncomputable def opMinDist (rule : S → LocalRule S) (access read : S → Prop) (u v : S) : Option Nat :=
  if hacc : access u ∧ read v then
    if h : ∃ k, HasOpLen rule u v k then some (Nat.find h) else none
  else none
noncomputable def depMinDist (deps : S → Finset S) (access read : S → Prop) (u v : S) : Option Nat :=
  if hacc : access u ∧ read v then
    if h : ∃ k, DepPath deps u v k then some (Nat.find h) else none
  else none

lemma hasOp_of_depPath (hFrag : SingleInputFragment deps rule) {u v : S} {k : Nat}
    (path : DepPath deps u v k) : HasOpLen rule u v k := by
  have hxy : x0 u u ≠ y0 u u := (x0_y0_diff_only u).1
  exact run_path_word_exists hFrag path (x0 u) (y0 u) hxy

lemma depBound_of_hasOpLen (hFrag : SingleInputFragment deps rule) {u v : S} {k : Nat}
    (hop : HasOpLen rule u v k) : ∃ m ≤ k, DepPath deps u v m := by
  obtain ⟨w, hlen, hdiff⟩ := hop
  have hxy : ∀ a, a ≠ u → x0 u a = y0 u a := (x0_y0_diff_only u).2
  obtain ⟨a, hxa, m, hm, path⟩ := run_cone_general rule deps hFrag.respects w (x0 u) (y0 u) v hdiff
  have hau : a = u := by
    by_contra hne; exact hxa (hxy a hne)
  subst hau
  exact ⟨m, by omega, path⟩

theorem criterion_exact_fragment (hFrag : SingleInputFragment deps rule)
    (access read : S → Prop) (u v : S) :
    opMinDist rule access read u v = depMinDist deps access read u v := by
  unfold opMinDist depMinDist
  by_cases hacc : access u ∧ read v
  · simp only [dif_pos hacc]
    by_cases hdep : ∃ k, DepPath deps u v k
    · have hop : ∃ k, HasOpLen rule u v k := by
        obtain ⟨k, hk⟩ := hdep
        exact ⟨k, hasOp_of_depPath hFrag hk⟩
      simp only [dif_pos hdep, dif_pos hop]
      congr 1
      apply le_antisymm
      · exact Nat.find_min' hop (hasOp_of_depPath hFrag (Nat.find_spec hdep))
      · have hspec := Nat.find_spec hop
        obtain ⟨m, hm, path⟩ := depBound_of_hasOpLen hFrag hspec
        exact le_trans (Nat.find_min' hdep path) hm
    · have hnotop : ¬ ∃ k, HasOpLen rule u v k := by
        intro hop; rcases hop with ⟨k, hk⟩
        obtain ⟨m, hm, path⟩ := depBound_of_hasOpLen hFrag hk
        exact hdep ⟨m, path⟩
      simp only [dif_neg hdep, dif_neg hnotop]
  · simp only [dif_neg hacc]

theorem fragment_edge_count_bound (hFrag : SingleInputFragment deps rule) [Fintype S] :
    (Finset.univ.sum (fun i : S => (deps i).card)) ≤ Fintype.card S := by
  calc
    (Finset.univ.sum (fun i : S => (deps i).card))
        ≤ Finset.univ.sum (fun _ : S => 1) := by
          apply Finset.sum_le_sum
          intro i hi
          exact hFrag.card_le_one i
    _ = Fintype.card S := by simp

end StructuralCriterion

section SearchSpaceBound
variable {S : Type} [Fintype S] [DecidableEq S]
abbrev PState (S : Type) := (S → Bool) × (S → Bool)
theorem pair_state_search_space_bound (n : Nat) :
    Fintype.card (PState (Fin n)) = 2 ^ (2 * n) := by
  change Fintype.card ((Fin n → Bool) × (Fin n → Bool)) = 2 ^ (2 * n)
  rw [Fintype.card_prod, Fintype.card_fun]
  simp [Fintype.card_fin, Fintype.card_bool]
  rw [← pow_add]
  congr 1
  omega
end SearchSpaceBound

section AdversarialCertificates
variable {M O Cert Q V : Type}
theorem untrusted_certificate_impossibility
    (obs : M → O) (cert : M → Cert) (query : M → Q → V)
    (predict : O → Cert → Q → Option V)
    (x y : M) (q : Q)
    (hobs : obs x = obs y) (hcert : cert x = cert y)
    (hdiff : query x q ≠ query y q)
    (hconf : predict (obs x) (cert x) q ≠ none) :
    ∃ w : V, predict (obs x) (cert x) q = some w ∧
      (w ≠ query x q ∨ w ≠ query y q) := by
  cases hp : predict (obs x) (cert x) q with
  | none => exact (hconf hp).elim
  | some w =>
      refine ⟨w, rfl, ?_⟩
      by_cases hx : w = query x q
      · right
        intro hy
        exact hdiff (hx.symm.trans hy)
      · left; exact hx

theorem untrusted_certificate_requires_abstention
    (obs : M → O) (cert : M → Cert) (query : M → Q → V)
    (predict : O → Cert → Q → Option V)
    (x y : M) (q : Q)
    (hobs : obs x = obs y) (hcert : cert x = cert y)
    (hdiff : query x q ≠ query y q) :
    predict (obs x) (cert x) q = none ∨
      ∃ w : V, predict (obs x) (cert x) q = some w ∧
        (w ≠ query x q ∨ w ≠ query y q) := by
  by_cases hp : predict (obs x) (cert x) q = none
  · exact Or.inl hp
  · exact Or.inr (untrusted_certificate_impossibility obs cert query predict x y q hobs hcert hdiff hp)

structure SignedCertificateRegime where
  C : M → Prop
  obs : M → O
  cert : M → Cert
  query : M → Q → V
  auth : M → Prop
  accepts : O → Cert → Prop

def AuthenticatedSound (K : SignedCertificateRegime (M:=M) (O:=O) (Cert:=Cert) (Q:=Q) (V:=V)) : Prop :=
  ∀ x : M, K.auth x → K.accepts (K.obs x) (K.cert x) → K.C x

theorem authenticated_certificate_regime_soundness
    (K : SignedCertificateRegime (M:=M) (O:=O) (Cert:=Cert) (Q:=Q) (V:=V))
    (hAuth : AuthenticatedSound K)
    (o : O) (c : Cert) (q : Q) (v : V)
    (hacc : K.accepts o c)
    (hunanim : ∀ m : M, K.C m → K.obs m = o → K.cert m = c → K.query m q = v)
    (x : M) (hobs : K.obs x = o) (hcert : K.cert x = c) (hauth : K.auth x) :
    K.C x ∧ K.query x q = v := by
  have hxacc : K.accepts (K.obs x) (K.cert x) := by rw [hobs, hcert]; exact hacc
  have hCx : K.C x := hAuth x hauth hxacc
  exact ⟨hCx, hunanim x hCx hobs hcert⟩

theorem authenticated_out_of_class_rejected
    (K : SignedCertificateRegime (M:=M) (O:=O) (Cert:=Cert) (Q:=Q) (V:=V))
    (hAuth : AuthenticatedSound K) (x : M) (hauth : K.auth x) (hnot : ¬ K.C x) :
    ¬ K.accepts (K.obs x) (K.cert x) := by
  intro hacc; exact hnot (hAuth x hauth hacc)
end AdversarialCertificates

section Boundary
theorem multi_input_not_fragment :
    ¬ SingleInputFragment (fun i : Fin 3 => if i = 0 then ({1, 2} : Finset (Fin 3)) else ∅)
      (fun _ _ => false) := by
  intro h
  have hc := h.card_le_one 0
  have hcard : (if (0 : Fin 3) = 0 then ({1, 2} : Finset (Fin 3)) else ∅).card = 2 := by
    simp
  rw [hcard] at hc
  omega
end Boundary

#print axioms NecessaryCausalGeometry.Stage6.criterion_exact_fragment
#print axioms NecessaryCausalGeometry.Stage6.fragment_edge_count_bound
#print axioms NecessaryCausalGeometry.Stage6.pair_state_search_space_bound
#print axioms NecessaryCausalGeometry.Stage6.untrusted_certificate_impossibility
#print axioms NecessaryCausalGeometry.Stage6.untrusted_certificate_requires_abstention
#print axioms NecessaryCausalGeometry.Stage6.authenticated_certificate_regime_soundness
#print axioms NecessaryCausalGeometry.Stage6.authenticated_out_of_class_rejected
#print axioms NecessaryCausalGeometry.Stage6.multi_input_not_fragment
end NecessaryCausalGeometry.Stage6
