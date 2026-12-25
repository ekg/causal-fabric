import Mathlib
import NecessaryOrganization.Realization
import NecessaryOrganization.JointEncoding

/-!
# Complete executable DAG ↔ partition equivalence

A `DagShape` is a finite `Network` equipped with a producer vertex for each
non-source edge and a natural-number level strictly decreasing along input
dependencies.  A `DagProgram` consists of positive finite alphabets and
executable source/gate/output-decoder tables; acyclic evaluation is defined by
well-founded recursion on edge level.  We prove that executable programs with
feasible decoder tables are equivalent to acyclic partition/relation
realizations, including capacities.
-/

namespace NecessaryOrganizationMathlib
namespace DagEquivalence

open NecessaryOrganization Partition Network Realization
open scoped BigOperators

noncomputable section

structure DagShape (n : Nat) (V E O : Type) where
  net : Network n V E O
  producer : (e : E) → net.sourceEdge e = false → V
  producer_mem : ∀ e h, e ∈ net.outEdges (producer e h)
  level : E → Nat
  source_level : ∀ e, net.sourceEdge e = true → level e = 0
  dep_level : ∀ e h, ∀ d ∈ net.inEdges (producer e h), level d < level e

def DagShape.deps {n : Nat} {V E O : Type} (sh : DagShape n V E O)
    (e : E) (h : sh.net.sourceEdge e = false) : Type :=
  {d : E // d ∈ sh.net.inEdges (sh.producer e h)}

structure DagProgram {n : Nat} {V E O : Type} (sh : DagShape n V E O) where
  q : E → Nat
  qpos : ∀ e, 0 < q e
  src : (e : E) → sh.net.sourceEdge e = true → Fin n → Fin (q e)
  gate : (e : E) → (h : sh.net.sourceEdge e = false) →
    ((d : sh.deps e h) → Fin (q d.1)) → Fin (q e)
  outDec : (j : O) → ((d : {d : E // d ∈ sh.net.outputEdges j}) → Fin (q d.1)) →
    Fin (classCount (sh.net.outputKernel j))
  capOK : ∀ e ∈ sh.net.edges, q e ≤ sh.net.cap e

def DagProgram.eval {n : Nat} {V E O : Type} {sh : DagShape n V E O}
    (prog : DagProgram sh) (x : Fin n) : (e : E) → Fin (prog.q e) := by
  let q := prog.q
  let rel := InvImage (· < ·) sh.level
  have hwf : WellFounded rel := InvImage.wf sh.level Nat.lt_wfRel.wf
  refine @WellFounded.fix E (fun e => Fin (q e)) rel hwf ?_
  intro e rec
  by_cases h : sh.net.sourceEdge e = true
  · exact prog.src e h x
  · have hf : sh.net.sourceEdge e = false := Bool.eq_false_iff.mpr h
    refine prog.gate e hf (fun d => rec d.1 ?_)
    exact sh.dep_level e hf d.1 d.2

private theorem eval_source_eq {n : Nat} {V E O : Type} {sh : DagShape n V E O}
    (prog : DagProgram sh) (x : Fin n) (e : E) (h : sh.net.sourceEdge e = true) :
    prog.eval x e = prog.src e h x := by
  unfold DagProgram.eval
  rw [WellFounded.fix_eq]
  simp [h]

private theorem eval_gate_eq {n : Nat} {V E O : Type} {sh : DagShape n V E O}
    (prog : DagProgram sh) (x : Fin n) (e : E) (h : sh.net.sourceEdge e = false) :
    prog.eval x e = prog.gate e h (fun d => prog.eval x d.1) := by
  unfold DagProgram.eval
  rw [WellFounded.fix_eq]
  simp [h]

/-- Feasibility: the output decoder on the recursively evaluated labels equals
the declared output-kernel class of the input. -/
def DagProgram.Feasible {n : Nat} {V E O : Type} {sh : DagShape n V E O}
    (prog : DagProgram sh) : Prop :=
  ∀ (j : O) (x : Fin n),
    prog.outDec j (fun d => prog.eval x d.1) = normalize (sh.net.outputKernel j) x

structure DagPartition {n : Nat} {V E O : Type} (sh : DagShape n V E O) where
  msg : E → Part n
  gateOK : ∀ (e : E) (h : sh.net.sourceEdge e = false),
    Refines (meetList (List.map msg (sh.net.inEdges (sh.producer e h)))) (msg e)
  outputOK : ∀ j : O,
    Refines (meetList (List.map msg (sh.net.outputEdges j))) (sh.net.outputKernel j)
  capOK : ∀ e ∈ sh.net.edges, classCount (msg e) ≤ sh.net.cap e

private theorem foldl_meet_refines_init {n : Nat} (init : Part n) (qs : List (Part n)) :
    Refines (qs.foldl meet init) init := by
  induction qs generalizing init with
  | nil => exact refines_refl init
  | cons q qs ih =>
    simp only [List.foldl_cons]
    exact refines_trans (ih (meet init q)) (meet_refines_left init q)

private theorem foldl_meet_refines_mem {n : Nat} (init : Part n) (qs : List (Part n))
    {p : Part n} (hp : p ∈ qs) :
    Refines (qs.foldl meet init) p := by
  induction qs generalizing init with
  | nil => simp at hp
  | cons q qs ih =>
    simp only [List.foldl_cons]
    rcases List.mem_cons.mp hp with hpq | hq
    · subst hpq
      exact refines_trans (foldl_meet_refines_init (meet init p) qs)
        (meet_refines_right init p)
    · exact ih (meet init q) hq

private theorem meetList_refines_mem {n : Nat} (ps : List (Part n)) {p : Part n}
    (hp : p ∈ ps) : Refines (meetList ps) p := by
  cases ps with
  | nil => simp at hp
  | cons q qs =>
    unfold meetList
    rcases List.mem_cons.mp hp with hpq | hq
    · subst hpq; exact foldl_meet_refines_init p qs
    · exact foldl_meet_refines_mem q qs hq

private theorem refines_self_of_meetList {n : Nat} (ps : List (Part n)) :
    ∀ p ∈ ps, Refines (meetList ps) p :=
  fun _ hp => meetList_refines_mem ps hp

private theorem meetList_kernel_iff {n : Nat} (ps : List (Part n)) (x y : Fin n) :
    meetList ps x = meetList ps y ↔ ∀ p ∈ ps, p x = p y := by
  constructor
  · intro h p hp
    exact meetList_refines_mem ps hp x y h
  · intro h
    cases ps with
    | nil =>
      -- meetList [] = top n; equality of top holds because top is normalized constant
      unfold meetList top
      have htop : normalizeNat (fun _ : Fin n => ()) x = normalizeNat (fun _ : Fin n => ()) y := by
        apply Fin.ext
        simp [normalizeNat, values, List.map_const', List.eraseDups]
      exact htop
    | cons q qs =>
      -- induction through foldl using pair kernel
      unfold meetList
      have hfold : ∀ (init : Part n) (l : List (Part n)),
          (∀ p, p = init ∨ p ∈ l → p x = p y) →
          l.foldl meet init x = l.foldl meet init y := by
        intro init l
        induction l generalizing init with
        | nil => intro h; exact h init (Or.inl rfl)
        | cons p ps ih =>
          intro h
          simp only [List.foldl_cons]
          apply ih (meet init p)
          intro t ht
          rcases ht with rfl | hmem
          · -- meet init p at x=y: normalizeNat pair; kernel iff pair equal
            change normalizeNat (fun z => (init z, p z)) x =
              normalizeNat (fun z => (init z, p z)) y
            apply (Partition.normalizeNat_kernel_iff (fun z => (init z, p z)) x y).mpr
            have hi : init x = init y := h init (Or.inl rfl)
            have hp : p x = p y := h p (Or.inr (by simp))
            exact Prod.ext hi hp
          · exact h t (Or.inr (by simp [hmem]))
      apply hfold q qs
      intro p hp
      rcases hp with rfl | hmem
      · exact h p (by simp)
      · exact h p (by simp [hmem])

private theorem classCount_le_codomain {n q : Nat} (f : Fin n → Fin q) :
    classCount (normalizeNat f) ≤ q := by
  haveI : Fintype (Fin q) := inferInstance
  rw [Partition.classCount_normalizeNat]
  let L := (values f).eraseDups
  have hnod : L.Nodup := eraseDups_nodup _
  have hsub : L ⊆ List.finRange q := by
    intro v _; exact List.mem_finRange v
  have hlen := List.Nodup.length_le_of_subset hnod hsub
  rw [List.length_finRange] at hlen
  change L.length ≤ q
  exact hlen

private theorem source_eq_false_of_not_true {e : _} (h : ¬ e = true) : e = false := by
  cases e <;> simp_all

private theorem norm_nat_eq_of_norm_eq {n : Nat} {p : Part n} {x y : Fin n}
    (h : normalize p x = normalize p y) : normalizeNat p x = normalizeNat p y := by
  apply Fin.ext
  have hv : (normalizeNat p x).val = (normalizeNat p y).val := by
    change (normalize p x).val = (normalize p y).val
    exact congrArg (fun z : Fin (classCount p) => z.val) h
  exact hv

private theorem msg_eq_of_normalize_eq {n : Nat} {p : Part n} {x y : Fin n}
    (h : normalize p x = normalize p y) : p x = p y :=
  (normalizeNat_kernel_iff p x y).mp (norm_nat_eq_of_norm_eq h)

private theorem norm_eq_of_msg_eq {n : Nat} {p : Part n} {x y : Fin n}
    (h : p x = p y) : normalize p x = normalize p y := by
  apply Fin.ext
  have hnat := (normalizeNat_kernel_iff p x y).mpr h
  change (normalizeNat p x).val = (normalizeNat p y).val
  exact congrArg (fun z : Fin n => z.val) hnat

private theorem dag_program_to_partition {n : Nat} {V E O : Type}
    (hn : 0 < n) {sh : DagShape n V E O} (prog : DagProgram sh)
    (hfeas : prog.Feasible) : Nonempty (DagPartition sh) := by
  classical
  let msgFun : (e : E) → Fin n → Fin (prog.q e) := fun e x => prog.eval x e
  let msg : E → Part n := fun e => normalizeNat (msgFun e)
  refine ⟨{
    msg := msg
    gateOK := ?_
    outputOK := ?_
    capOK := ?_ }⟩
  · intro e hsrc x y hxy
    have hdeps : ∀ d ∈ sh.net.inEdges (sh.producer e hsrc), msg d x = msg d y := by
      intro d hd
      exact meetList_refines_mem (List.map msg (sh.net.inEdges (sh.producer e hsrc)))
        (List.mem_map.mpr ⟨d, hd, rfl⟩) x y hxy
    have hevald : ∀ d : sh.deps e hsrc, msgFun d.1 x = msgFun d.1 y := by
      intro d
      exact (normalizeNat_kernel_iff (msgFun d.1) x y).mp (hdeps d.1 d.2)
    apply (normalizeNat_kernel_iff (msgFun e) x y).mpr
    dsimp [msgFun]
    rw [eval_gate_eq prog x e hsrc, eval_gate_eq prog y e hsrc]
    congr 1
    funext d
    exact hevald d
  · intro j x y hxy
    have hdeps : ∀ d ∈ sh.net.outputEdges j, msg d x = msg d y := by
      intro d hd
      exact meetList_refines_mem (List.map msg (sh.net.outputEdges j))
        (List.mem_map.mpr ⟨d, hd, rfl⟩) x y hxy
    have hevald : ∀ d : {d : E // d ∈ sh.net.outputEdges j},
        prog.eval x d.1 = prog.eval y d.1 := by
      intro d
      have h := hdeps d.1 d.2
      exact (normalizeNat_kernel_iff (msgFun d.1) x y).mp h
    apply msg_eq_of_normalize_eq
    have hx := hfeas j x
    have hy := hfeas j y
    rw [← hx, ← hy]
    congr 1
    funext d
    exact hevald d
  · intro e he
    dsimp [msg]
    exact le_trans (classCount_le_codomain (msgFun e)) (prog.capOK e he)

private theorem dag_partition_to_program {n : Nat} {V E O : Type}
    (hn : 0 < n) {sh : DagShape n V E O} (R : DagPartition sh) :
    ∃ prog : DagProgram sh, prog.Feasible := by
  classical
  have hpos : ∀ e : E, 0 < classCount (R.msg e) := fun e =>
    Partition.classCount_pos_of_pos hn (R.msg e)
  let q : E → Nat := fun e => classCount (R.msg e)
  let gate : (e : E) → (h : sh.net.sourceEdge e = false) →
      ((d : sh.deps e h) → Fin (q d.1)) → Fin (q e) := by
    intro e h tup
    by_cases hex : ∃ x : Fin n, ∀ d : sh.deps e h, normalize (R.msg d.1) x = tup d
    · exact normalize (R.msg e) (Classical.choose hex)
    · exact ⟨0, hpos e⟩
  let outDec : (j : O) → ((d : {d : E // d ∈ sh.net.outputEdges j}) → Fin (q d.1)) →
      Fin (classCount (sh.net.outputKernel j)) := by
    intro j tup
    by_cases hex : ∃ x : Fin n, ∀ d : {d : E // d ∈ sh.net.outputEdges j},
        normalize (R.msg d.1) x = tup d
    · exact normalize (sh.net.outputKernel j) (Classical.choose hex)
    · exact ⟨0, Partition.classCount_pos_of_pos hn _⟩
  let prog : DagProgram sh := {
    q := q
    qpos := hpos
    src := fun e h x => normalize (R.msg e) x
    gate := gate
    outDec := outDec
    capOK := R.capOK }
  have heval : ∀ (L : Nat) (e : E), sh.level e = L → ∀ x : Fin n,
      prog.eval x e = normalize (R.msg e) x := by
    intro L
    induction L using Nat.strong_induction_on with
    | ind L ih =>
      intro e hlev x
      by_cases hsrc : sh.net.sourceEdge e = true
      · rw [eval_source_eq prog x e hsrc]
      · have hf : sh.net.sourceEdge e = false := Bool.eq_false_iff.mpr hsrc
        rw [eval_gate_eq prog x e hf]
        dsimp [prog]
        -- evaluate gate choice
        have htuple : ∀ d : sh.deps e hf,
            normalize (R.msg d.1) x = (fun d => prog.eval x d.1) d := by
          intro d
          have hlt : sh.level d.1 < sh.level e := sh.dep_level e hf d.1 d.2
          have hltL : sh.level d.1 < L := by omega
          have h := ih (sh.level d.1) hltL d.1 rfl x
          dsimp [prog] at h
          exact h.symm
        have hex : ∃ y : Fin n, ∀ d : sh.deps e hf,
            normalize (R.msg d.1) y = prog.eval x d.1 := ⟨x, htuple⟩
        dsimp [gate]
        rw [dif_pos hex]
        have hch := Classical.choose_spec hex
        have hmsge : R.msg e (Classical.choose hex) = R.msg e x := by
          apply R.gateOK e hf _ _ _
          apply (meetList_kernel_iff (List.map R.msg (sh.net.inEdges (sh.producer e hf))) _ _).mpr
          intro p hp
          rcases List.mem_map.mp hp with ⟨d, hd, rfl⟩
          have hn1 := hch ⟨d, hd⟩
          have hn2 := htuple ⟨d, hd⟩
          exact msg_eq_of_normalize_eq (hn1.trans hn2.symm)
        rw [norm_eq_of_msg_eq hmsge]
  refine ⟨prog, ?_⟩
  intro j x
  dsimp [prog]
  dsimp [outDec]
  have htuple : ∀ d : {d : E // d ∈ sh.net.outputEdges j},
      normalize (R.msg d.1) x = prog.eval x d.1 := by
    intro d
    exact (heval (sh.level d.1) d.1 rfl x).symm
  have hex : ∃ y : Fin n, ∀ d : {d : E // d ∈ sh.net.outputEdges j},
      normalize (R.msg d.1) y = prog.eval x d.1 := ⟨x, htuple⟩
  rw [dif_pos hex]
  have hch := Classical.choose_spec hex
  have homo : sh.net.outputKernel j (Classical.choose hex) = sh.net.outputKernel j x := by
    apply R.outputOK j _ _ _
    apply (meetList_kernel_iff (List.map R.msg (sh.net.outputEdges j)) _ _).mpr
    intro p hp
    rcases List.mem_map.mp hp with ⟨d, hd, rfl⟩
    have hn1 := hch ⟨d, hd⟩
    have hn2 := htuple ⟨d, hd⟩
    exact msg_eq_of_normalize_eq (hn1.trans hn2.symm)
  exact norm_eq_of_msg_eq homo

/-- Complete operational executable DAG ↔ acyclic partition realization
equivalence (with capacities) for finite `DagShape`s. -/
theorem dag_program_iff_partition {n : Nat} {V E O : Type} (hn : 0 < n)
    (sh : DagShape n V E O) :
    (∃ prog : DagProgram sh, prog.Feasible) ↔ Nonempty (DagPartition sh) := by
  constructor
  · intro h
    rcases h with ⟨prog, hf⟩
    exact dag_program_to_partition hn prog hf
  · intro h
    rcases h with ⟨R⟩
    exact dag_partition_to_program hn R

end

end DagEquivalence
end NecessaryOrganizationMathlib
