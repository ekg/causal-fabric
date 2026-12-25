import Mathlib

/-!
# Round-25 operational causal encoder and D=1 memory lower bound

We define a finite deterministic causal encoder with joint state, causal
transition and stream outputs.  Under the saturation properties at every state
(uniform length-2 output fibers and exact-one-stream collision for continuations
with different first source symbol), any encoder with source alphabet
`Fin q × Fin q` and q>=2 has at least q^2 joint states in configuration after one
source commitment.  This is the D=1 instance of the general q^(2D) memory law;
the general-D history-injection proof is recorded in the Round-25 manuscript.
-/

namespace NecessaryOrganizationMathlib
namespace Round25
namespace CausalOperational

universe u

/-- Finite deterministic causal encoder over source alphabet `X = Fin q × Fin q`. -/
structure CausalEncoder (q m : Nat) where
  State : Type u
  instFintype : Fintype State
  instDecEq : DecidableEq State
  init : State
  step : State → Fin q × Fin q → State
  out : Fin m → State → Fin q × Fin q → Fin q

attribute [instance] CausalEncoder.instFintype CausalEncoder.instDecEq

/-- Length-2 output word of stream `i` from state `s` under a two-symbol
source continuation `u : Fin 2 → Fin q × Fin q`. -/
def word2 {q m : Nat} (enc : CausalEncoder q m) (s : enc.State) (i : Fin m)
    (u : Fin 2 → Fin q × Fin q) : Fin 2 → Fin q :=
  fun t => if t.val = 0 then enc.out i s (u 0)
           else enc.out i (enc.step s (u 0)) (u 1)

/-- Uniform output fibers at a state: every length-2 q-ary word has exactly
`q*q` preimages among the `(q*q)^2` source continuations. -/
def UniformAt {q m : Nat} (enc : CausalEncoder q m) (s : enc.State) : Prop :=
  ∀ i : Fin m, ∀ w : Fin 2 → Fin q,
    (Finset.univ.filter (fun u : Fin 2 → Fin q × Fin q => word2 enc s i u = w)).card = q * q

/-- Exact-one-stream collision for continuations whose first source symbol differs. -/
def ExactOneAt {q m : Nat} (enc : CausalEncoder q m) (s : enc.State) : Prop :=
  ∀ u v : Fin 2 → Fin q × Fin q, u 0 ≠ v 0 →
    ∃! i : Fin m, word2 enc s i u = word2 enc s i v

/-- Saturation property at every state (stronger than reachable-state version). -/
def Saturated {q m : Nat} (enc : CausalEncoder q m) : Prop :=
  ∀ s : enc.State, UniformAt enc s ∧ ExactOneAt enc s

/-- For q>=2, some field element differs from any given one. -/
lemma exists_fin_ne {q : Nat} (hq : 2 ≤ q) (c : Fin q) : ∃ d : Fin q, d ≠ c := by
  by_cases h : c.val = 0
  · refine ⟨⟨1, by omega⟩, ?_⟩
    intro hd
    have hv : (1 : Nat) = c.val := congrArg Fin.val hd
    omega
  · refine ⟨⟨0, by omega⟩, ?_⟩
    intro hd
    have hv : (0 : Nat) = c.val := congrArg Fin.val hd
    exact h hv.symm

/-- D=1 memory lower bound from saturation: an encoder over `Fin q × Fin q`
with q>=2 whose states satisfy saturation has at least q^2 states, because the
q^2 one-symbol histories must inject into states after one source commitment. -/
theorem memory_lower_bound_D1 {q m : Nat} (hq : 2 ≤ q)
    (enc : CausalEncoder q m) (hs : Saturated enc) :
    q ^ 2 ≤ Fintype.card enc.State := by
  classical
  let X := Fin q × Fin q
  let z0 : Fin q × Fin q := (⟨0, by omega⟩, ⟨0, by omega⟩)
  -- function mapping a one-symbol history to the state after that symbol
  let st1 : Fin q × Fin q → enc.State := fun x => enc.step enc.init x
  have hinj : Function.Injective st1 := by
    intro x x' hxx'
    by_contra hne
    -- saturation at init and at merged state s
    have hsat_init := hs enc.init
    have sinit := hsat_init.2
    let s := st1 x
    have hsat_s := hs s
    have huni_s := hsat_s.1
    -- continuations with first symbol x or x' and second symbol z
    let u : (Fin q × Fin q) → (Fin 2 → X) := fun z t => if t.val = 0 then x else z
    let v : (Fin q × Fin q) → (Fin 2 → X) := fun z t => if t.val = 0 then x' else z
    -- at the first two continuations there is a unique matching stream
    have hfirst := sinit (u z0) (v z0) (by
      intro h
      have hxeq : x = x' := by simpa [u, v, z0] using h
      exact hne hxeq)
    rcases hfirst with ⟨i0, hi0_eq, hi0_uniq⟩
    -- any stream agreeing at time 0 agrees on the full 2-word when second symbol is same
    have hword_same : ∀ (z : Fin q × Fin q) (i : Fin m),
        word2 enc enc.init i (u z) = word2 enc enc.init i (v z) ↔
          enc.out i enc.init x = enc.out i enc.init x' := by
      intro z i
      constructor
      · intro h
        have h0 := congrFun h (0 : Fin 2)
        simpa [word2, u, v] using h0
      · intro h0
        have hstep : enc.step enc.init x = enc.step enc.init x' := by
          simpa [st1] using hxx'
        funext t
        fin_cases t <;> simp [word2, u, v, h0, hstep]
    -- Stream i0 is the unique stream with equal first output symbol
    have hfirst_unique : ∀ i : Fin m,
        enc.out i enc.init x = enc.out i enc.init x' → i = i0 := by
      intro i hi
      have hw := (hword_same z0 i).2 hi
      exact hi0_uniq i hw
    -- For arbitrary z,z', exact-one-collision forces i0 to match both outputs
    have hi0_arb : ∀ z z' : Fin q × Fin q,
        enc.out i0 s z = enc.out i0 s z' := by
      intro z z'
      have h := sinit (u z) (v z') (by
        intro heq
        have : x = x' := by simpa [u, v] using heq
        exact hne this)
      rcases h with ⟨i, hi, huniq⟩
      have h0 := congrFun hi (0 : Fin 2)
      have h0' : enc.out i enc.init x = enc.out i enc.init x' := by
        simpa [word2, u, v] using h0
      have hii0 : i = i0 := hfirst_unique i h0'
      have hi' : word2 enc enc.init i0 (u z) = word2 enc enc.init i0 (v z') := by
        simpa [hii0] using hi
      have h1 := congrFun hi' (1 : Fin 2)
      have h1' : enc.out i0 (enc.step enc.init x) z = enc.out i0 (enc.step enc.init x') z' := by
        simpa [word2, u, v] using h1
      have hstep : enc.step enc.init x = enc.step enc.init x' := by
        simpa [st1] using hxx'
      have hsx : enc.step enc.init x' = s := by
        have : enc.step enc.init x = s := rfl
        rw [← hstep, this]
      rw [hsx] at h1'
      exact h1' 
    -- choose z=z0 and see output function constant
    have hconst : ∀ z : Fin q × Fin q, enc.out i0 s z = enc.out i0 s z0 := fun z => hi0_arb z z0
    let c : Fin q := enc.out i0 s z0
    obtain ⟨d, hdc⟩ := exists_fin_ne hq c
    let w : Fin 2 → Fin q := fun t => if t.val = 0 then d else ⟨0, by omega⟩
    have hcard := huni_s i0 w
    have hpos : 0 < (Finset.univ.filter (fun u : Fin 2 → Fin q × Fin q =>
        word2 enc s i0 u = w)).card := by
      rw [hcard]
      have : 0 < q := by omega
      nlinarith
    rcases Finset.card_pos.mp hpos with ⟨u, hu⟩
    have huw : word2 enc s i0 u = w := (Finset.mem_filter.mp hu).2
    have h0 := congrFun huw (0 : Fin 2)
    have hleft : enc.out i0 s (u 0) = d := by
      simpa [word2, w] using h0
    have hright : enc.out i0 s (u 0) = c := hconst (u 0)
    exact hdc (hleft.symm.trans hright)
  -- injectivity gives q^2 <= card State
  have hle := Fintype.card_le_of_injective st1 hinj
  have hcardX : Fintype.card (Fin q × Fin q) = q ^ 2 := by
    simp [Fintype.card_prod, pow_two]
  simpa [hcardX] using hle

end CausalOperational
end Round25
end NecessaryOrganizationMathlib
