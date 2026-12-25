import NecessaryOrganizationMathlib.Round26.CausalTimeVaryingRemediation

/-!
# Round-26 rigidity and transition-matrix theorem

For a finite deterministic encoder at optimal stream count, optimal memory and
exact saturation, every length-D history map is bijective from every state, and
the transition adjacency matrix satisfies `A^D = J` (all entries equal one).
-/

open NecessaryOrganizationMathlib.Round25.CausalOperational
open NecessaryOrganizationMathlib.Round25.CausalOperationalGeneral
open NecessaryOrganizationMathlib.Round25.CausalOperationalCollision
open scoped BigOperators
namespace NecessaryOrganizationMathlib
namespace Round26
namespace CausalRigidity
variable {q m D : Nat}
-- copied lemma from temp
lemma allState_hist_bijection (hq : 2 ≤ q) (enc : CausalEncoder q m) (hd : Decodes enc D)
    (hm : m = (q + 1) * q ^ D) (hcard : Fintype.card enc.State = q ^ (2 * D)) :
    ∀ s : enc.State, Function.Bijective (fun h : Fin D → Fin q × Fin q =>
      applyList enc s (List.ofFn h)) := by
  classical
  intro s
  have hs := saturation_of_stream_equality hq hd hm
  let f : (Fin D → Fin q × Fin q) → enc.State := fun h =>
    applyList enc s (List.ofFn h)
  have hinj : Function.Injective f := by
    intro h h' heq
    have hlist := hist_injection_aux (enc := enc) (D := D) hq hs D le_rfl s
      (List.ofFn h) (List.ofFn h') List.length_ofFn List.length_ofFn heq
    exact List.ofFn_inj.mp hlist
  have hcarddom : Fintype.card (Fin D → Fin q × Fin q) = q ^ (2 * D) := by
    simp [Fintype.card_fun, Fintype.card_prod]
    have hq2 : q * q = q ^ 2 := by ring
    rw [hq2, pow_mul]
  exact (Fintype.bijective_iff_injective_and_card f).mpr
    ⟨hinj, by rw [hcarddom, hcard]⟩

noncomputable def pathCard {q m : Nat} (enc : CausalEncoder q m) (n : Nat)
    (s t : enc.State) : Nat := by
  classical
  exact Fintype.card {u : Fin n → Fin q × Fin q //
    applyList enc s (List.ofFn u) = t}

lemma pathCard_eq_one {q m D : Nat} (hq : 2 ≤ q) (enc : CausalEncoder q m)
    (hd : Decodes enc D) (hm : m = (q + 1) * q ^ D)
    (hcard : Fintype.card enc.State = q ^ (2 * D)) (s t : enc.State) :
    pathCard enc D s t = 1 := by
  classical
  unfold pathCard
  have hbij := allState_hist_bijection (q := q) (m := m) (D := D) hq enc hd hm hcard s
  have hnonempty : Nonempty {u : Fin D → Fin q × Fin q //
      applyList enc s (List.ofFn u) = t} := by
    obtain ⟨u, hu⟩ := hbij.surjective t
    exact ⟨⟨u, hu⟩⟩
  rw [Fintype.card_eq_one_iff]
  obtain ⟨⟨u0, hu0⟩⟩ := hnonempty
  refine ⟨⟨u0, hu0⟩, ?_⟩
  intro y
  apply Subtype.ext
  apply hbij.injective
  exact y.2.trans hu0.symm

noncomputable def transCount {q m : Nat} (enc : CausalEncoder q m)
    (s t : enc.State) : Nat := by
  classical
  exact Fintype.card {x : Fin q × Fin q // enc.step s x = t}

noncomputable def transitionMatrix {q m : Nat} (enc : CausalEncoder q m) :
    Matrix enc.State enc.State Nat := by
  classical
  exact fun s t => transCount enc s t

lemma pathCard_zero (enc : CausalEncoder q m) (s t : enc.State) :
    pathCard enc 0 s t = if s = t then 1 else 0 := by
  classical
  unfold pathCard
  by_cases h : s = t
  · subst h
    have huniq : Unique {u : Fin 0 → Fin q × Fin q //
        applyList enc s (List.ofFn u) = s} := by
      refine ⟨⟨fun i => Fin.elim0 i, by simp [applyList]⟩, ?_⟩
      intro y; apply Subtype.ext; funext i; exact Fin.elim0 i
    simp [Fintype.card_unique]
  · have hempty : IsEmpty {u : Fin 0 → Fin q × Fin q //
        applyList enc s (List.ofFn u) = t} := by
      refine ⟨fun y => h ?_⟩
      have : applyList enc s (List.ofFn y.1) = s := by simp [applyList]
      exact this.symm.trans y.2
    simp [Fintype.card_eq_zero, h]

lemma pathCard_succ (enc : CausalEncoder q m) (n : Nat) (s t : enc.State) :
    pathCard enc (n + 1) s t =
      ∑ u : enc.State, transCount enc s u * pathCard enc n u t := by
  classical
  -- decomposition equivalence
  let E : {w : Fin (n + 1) → Fin q × Fin q //
      applyList enc s (List.ofFn w) = t} ≃
      Sigma (fun x : Fin q × Fin q =>
        {v : Fin n → Fin q × Fin q // applyList enc (enc.step s x) (List.ofFn v) = t}) :=
    { toFun := fun w =>
        ⟨w.1 0, ⟨Fin.tail w.1, by
          have hw : w.1 = Fin.cons (w.1 0) (Fin.tail w.1) :=
            (Fin.cons_self_tail w.1).symm
          have hof : List.ofFn w.1 =
              List.ofFn (Fin.cons (w.1 0) (Fin.tail w.1)) := congrArg List.ofFn hw
          have hcons : List.ofFn (Fin.cons (w.1 0) (Fin.tail w.1)) =
              w.1 0 :: List.ofFn (Fin.tail w.1) := by
            rw [List.ofFn_succ]; rfl
          have h := w.2
          rw [hof, hcons] at h
          simpa [applyList] using h⟩⟩
      invFun := fun z =>
        ⟨Fin.cons z.1 z.2.1, by
          have hcons : List.ofFn (Fin.cons z.1 z.2.1) =
              z.1 :: List.ofFn z.2.1 := by rw [List.ofFn_succ]; rfl
          simp [hcons, applyList, z.2.2]⟩
      left_inv := by
        intro w
        apply Subtype.ext
        funext i
        refine Fin.cases ?_ ?_ i
        · rfl
        · intro j; rfl
      right_inv := by
        intro z
        rcases z with ⟨x, v⟩
        apply Sigma.ext
        · rfl
        · exact HEq.rfl }
  calc
    pathCard enc (n + 1) s t =
        Fintype.card {w : Fin (n + 1) → Fin q × Fin q //
          applyList enc s (List.ofFn w) = t} := rfl
    _ = Fintype.card (Sigma (fun x : Fin q × Fin q =>
        {v : Fin n → Fin q × Fin q // applyList enc (enc.step s x) (List.ofFn v) = t})) :=
      Fintype.card_congr E
    _ = ∑ x : Fin q × Fin q, pathCard enc n (enc.step s x) t := by
      simp [pathCard, Fintype.card_sigma]
    _ = ∑ u : enc.State, transCount enc s u * pathCard enc n u t := by
      have hfib := Finset.sum_fiberwise (Finset.univ : Finset (Fin q × Fin q))
        (fun x => enc.step s x) (fun x => pathCard enc n (enc.step s x) t)
      rw [← hfib]
      apply Finset.sum_congr rfl
      intro u _
      have hconst : ∀ x ∈ Finset.univ.filter (fun x : Fin q × Fin q => enc.step s x = u),
          pathCard enc n (enc.step s x) t = pathCard enc n u t := by
        intro x hx
        have hx' := (Finset.mem_filter.mp hx).2
        rw [hx']
      have hcard : (Finset.univ.filter (fun x : Fin q × Fin q => enc.step s x = u)).card =
          transCount enc s u := by
        simp [transCount, Fintype.card_subtype]
      rw [Finset.sum_congr rfl hconst, Finset.sum_const, hcard]
      simp [Nat.mul_comm]

lemma transitionMatrix_pow_eq_pathCard (enc : CausalEncoder q m) :
    ∀ (n : Nat) (s t : enc.State),
      (transitionMatrix enc ^ n) s t = pathCard enc n s t := by
  intro n
  induction n with
  | zero =>
      intro s t
      rw [pow_zero, Matrix.one_apply, pathCard_zero]
  | succ n ih =>
      intro s t
      rw [pow_succ']
      rw [Matrix.mul_apply]
      simp_rw [ih]
      rw [pathCard_succ]
      apply Finset.sum_congr rfl
      intro u _
      simp [transitionMatrix, transCount]

theorem transitionMatrix_pow_eq_one {q m D : Nat} (hq : 2 ≤ q) (enc : CausalEncoder q m)
    (hd : Decodes enc D) (hm : m = (q + 1) * q ^ D)
    (hcard : Fintype.card enc.State = q ^ (2 * D)) :
    transitionMatrix enc ^ D = fun _ _ => (1 : Nat) := by
  ext s t
  rw [transitionMatrix_pow_eq_pathCard]
  exact pathCard_eq_one hq enc hd hm hcard s t

lemma transCount_row_sum (enc : CausalEncoder q m) (s : enc.State) :
    ∑ t : enc.State, transCount enc s t = q * q := by
  classical
  have h := Finset.sum_fiberwise (Finset.univ : Finset (Fin q × Fin q))
    (fun x => enc.step s x) (fun _ => (1 : Nat))
  have hR : (∑ _i : Fin q × Fin q, (1 : Nat)) = q * q := by
    simp [Fintype.card_prod]
  rw [hR] at h
  rw [← h]
  apply Finset.sum_congr rfl
  intro t _
  have hf : (Finset.univ.filter (fun x : Fin q × Fin q => enc.step s x = t)).card =
      transCount enc s t := by
    simp [transCount, Fintype.card_subtype]
  rw [← hf]
  simp

lemma transitionMatrix_row_sum (enc : CausalEncoder q m) (s : enc.State) :
    ∑ t : enc.State, transitionMatrix enc s t = q * q := by
  simpa [transitionMatrix] using transCount_row_sum enc s

end CausalRigidity
end Round26
end NecessaryOrganizationMathlib
