import Mathlib
import NecessaryOrganization.HypergraphCollapse
import NecessaryOrganizationMathlib.MDS

namespace NecessaryOrganizationMathlib
namespace HypergraphMDS

open NecessaryOrganization Partition Network HypergraphCollapse
open NecessaryOrganizationMathlib.MDS
open scoped BigOperators

noncomputable section
noncomputable instance factPrime2 : Fact (Nat.Prime 2) := ⟨by decide⟩
abbrev GF (s : Nat) := GaloisField 2 s
noncomputable instance fintypeGF (s : Nat) : Fintype (GF s) := Fintype.ofFinite (GF s)

private theorem card_GF (s : Nat) (hs : 0 < s) : Fintype.card (GF s) = 2 ^ s := by
  have h := GaloisField.card (p := 2) (n := s) (by omega)
  rw [Nat.card_eq_fintype_card] at h
  exact h

private theorem pow_two_ge_self (n : Nat) : n ≤ 2 ^ n := by
  induction n with
  | zero => norm_num
  | succ n ih =>
    rw [Nat.pow_succ]
    have h2 : n + 1 ≤ 2 ^ n + 1 := by omega
    have h3 : 2 ^ n + 1 ≤ 2 * 2 ^ n := by
      have h1 : 1 ≤ 2 ^ n := Nat.one_le_two_pow
      omega
    calc n + 1 ≤ 2 ^ n + 1 := h2
      _ ≤ 2 * 2 ^ n := h3
      _ = 2 ^ n * 2 := by rw [Nat.mul_comm]
      _ = 2 ^ (n + 1) := (Nat.pow_succ _ _).symm

private theorem ceilLog2_le_pow (q : Nat) : q ≤ 2 ^ ceilLog2 q := Network.ceilLog2_spec q

/-- Finite hypergraph on `Fin m`, edges as finite vertex sets. -/
abbrev HGraph (m : Nat) := Finset (Finset (Fin m))

/-- Full-recovery message model: each vertex sends a function on the common
input `Fin (2^t)` with alphabet `Fin (q v)`; every hyperedge's joint messages
are injective on the input. -/
def HFeas {m : Nat} (H : HGraph m) (t : Nat) (q : Fin m → Nat)
    (f : ∀ v : Fin m, Fin (2 ^ t) → Fin (q v)) : Prop :=
  ∀ e ∈ H, Function.Injective
    (fun x : Fin (2 ^ t) => fun v : e => f v.1 x)

def WCost {m : Nat} (w : Fin m → ℝ) (t : Nat) (q : Fin m → Nat) : ℝ :=
  ∑ v : Fin m, w v * (ceilLog2 (q v) : ℝ)

def CoverCosts {m : Nat} (H : HGraph m) (w : Fin m → ℝ) : Set ℝ :=
  { c | ∃ x : Fin m → ℝ, (∀ v, 0 ≤ x v) ∧
      (∀ e ∈ H, (1 : ℝ) ≤ ∑ v ∈ e, x v) ∧
      c = ∑ v : Fin m, w v * x v }

def tauF {m : Nat} (H : HGraph m) (w : Fin m → ℝ) : ℝ := sInf (CoverCosts H w)

private theorem cover_nonempty {m : Nat} (H : HGraph m) (w : Fin m → ℝ)
    (hne : ∀ e ∈ H, e.Nonempty) : (CoverCosts H w).Nonempty := by
  refine ⟨∑ v, w v * 1, ?_⟩
  refine ⟨fun _ => 1, ?_, ?_, by simp⟩
  · intro v; norm_num
  · intro e he
    have hpos : 0 < e.card := Finset.card_pos.mpr (hne e he)
    simp only [Finset.sum_const, nsmul_eq_mul, mul_one]
    exact_mod_cast hpos
private theorem cover_bddBelow {m : Nat} (H : HGraph m) (w : Fin m → ℝ)
    (hw : ∀ v, 0 ≤ w v) : BddBelow (CoverCosts H w) := by
  refine ⟨0, ?_⟩
  rintro c ⟨x, hx0, hxe, rfl⟩
  exact Finset.sum_nonneg (fun v _ => mul_nonneg (hw v) (hx0 v))

private theorem fintype_card_pi_edge {m : Nat} (q : Fin m → Nat) (e : Finset (Fin m)) :
    Fintype.card ((v : e) → Fin (q v.1)) = ∏ v : e, q v.1 := by
  rw [Fintype.card_pi]
  apply Finset.prod_congr rfl
  intro v hv
  simp

private theorem prod_q_le_pow_cost {m : Nat} (q : Fin m → Nat) (e : Finset (Fin m)) :
    ∏ v : e, q v.1 ≤ 2 ^ (∑ v : e, ceilLog2 (q v.1)) := by
  calc
    ∏ v : e, q v.1 ≤ ∏ v : e, 2 ^ ceilLog2 (q v.1) := by
      apply Finset.prod_le_prod
      intro v hv
      exact ceilLog2_le_pow (q v.1)
    _ = 2 ^ (∑ v : e, ceilLog2 (q v.1)) := by
      rw [Finset.prod_pow_eq_pow_sum]

private theorem hypergraph_lower_bound {m t : Nat} (H : HGraph m)
    (w : Fin m → ℝ) (hw : ∀ v, 0 ≤ w v)
    (hne : ∀ e ∈ H, e.Nonempty) (ht : 0 < t)
    (q : Fin m → Nat) (f : ∀ v : Fin m, Fin (2 ^ t) → Fin (q v))
    (hf : HFeas H t q f) :
    (t : ℝ) * tauF H w ≤ WCost w t q := by
  have htpos : (0 : ℝ) < (t : ℝ) := by exact_mod_cast ht
  let c : Fin m → Nat := fun v => ceilLog2 (q v)
  let x : Fin m → ℝ := fun v => (c v : ℝ) / (t : ℝ)
  have hx0 : ∀ v, 0 ≤ x v := by
    intro v; dsimp [x]; positivity
  have hxe : ∀ e ∈ H, (1 : ℝ) ≤ ∑ v ∈ e, x v := by
    intro e he
    have hinj := hf e he
    have hcard := Fintype.card_le_of_injective
      (fun x : Fin (2 ^ t) => fun v : e => f v.1 x) hinj
    rw [Fintype.card_fin, fintype_card_pi_edge (m := m) q e] at hcard
    have hprod := prod_q_le_pow_cost q e
    have hpow : 2 ^ t ≤ 2 ^ (∑ v : e, c v.1) := le_trans hcard hprod
    have hsum : t ≤ ∑ v : e, c v.1 := by
      exact (Nat.pow_le_pow_iff_right (by decide : 1 < 2)).mp hpow
    have hsum' : (t : ℝ) ≤ ∑ v : e, (c v.1 : ℝ) := by exact_mod_cast hsum
    dsimp [x]
    rw [← Finset.sum_attach e (fun v => (c v : ℝ) / (t : ℝ))]
    rw [← Finset.sum_div]
    have : (1 : ℝ) ≤ (∑ v : e, (c v.1 : ℝ)) / (t : ℝ) := by
      rw [le_div_iff₀ htpos]; simpa using hsum'
    simpa using this
  have hmem : (∑ v : Fin m, w v * x v) ∈ CoverCosts H w := ⟨x, hx0, hxe, rfl⟩
  have hle := csInf_le (cover_bddBelow H w hw) hmem
  have hcost : (∑ v : Fin m, w v * x v) = WCost w t q / (t : ℝ) := by
    unfold WCost
    dsimp [x, c]
    rw [Finset.sum_div]
    apply Finset.sum_congr rfl
    intro v hv
    field_simp
  rw [hcost] at hle
  rw [le_div_iff₀ htpos] at hle
  simpa [tauF, mul_comm] using hle

private theorem ceil_le_of_real_bound {a : ℝ} {R : Nat} (hR : 0 ≤ (R : ℝ) * a) :
    (Nat.ceil ((R : ℝ) * a) : ℝ) ≤ (R : ℝ) * a + 1 := by
  have hf := Nat.ceil_le_floor_add_one ((R : ℝ) * a)
  have hfl := Nat.floor_le hR
  have hf' : (Nat.ceil ((R : ℝ) * a) : ℝ) ≤ (Nat.floor ((R : ℝ) * a) : ℝ) + 1 := by
    exact_mod_cast hf
  linarith

private theorem ceil_ge_of_real_bound {a : ℝ} (hR : 0 ≤ (R : ℝ) * a) :
    (R : ℝ) * a ≤ (Nat.ceil ((R : ℝ) * a) : ℝ) := by
  simpa using Nat.le_ceil ((R : ℝ) * a)

/-- Direct MDS block construction for any cover `x`, scale `R`, field degree `s`
and remainder `r`, with input length `t=R*s+r` and `2^s` large enough for the
total number of shares. -/
theorem mds_block_construction {m : Nat} (H : HGraph m)
    (w : Fin m → ℝ) (hw : ∀ v, 0 ≤ w v)
    (hne : ∀ e ∈ H, e.Nonempty)
    (x : Fin m → ℝ) (hx0 : ∀ v, 0 ≤ x v)
    (hxe : ∀ e ∈ H, (1 : ℝ) ≤ ∑ v ∈ e, x v)
    (R s r : Nat) (hR : 0 < R) (hs : 0 < s) (ht : R * s + r = (R * s + r))
    (hfield : (∑ v : Fin m, Nat.ceil ((R : ℝ) * x v)) ≤ 2 ^ s)
    (t : Nat) (htdef : t = R * s + r) (hr : r < R) :
    ∃ q : Fin m → Nat, ∃ f : ∀ v : Fin m, Fin (2 ^ t) → Fin (q v),
      HFeas H t q f ∧
        WCost w t q ≤ (t : ℝ) * (∑ v : Fin m, w v * x v) +
          (s : ℝ) * (∑ v : Fin m, w v) + (r : ℝ) * (∑ v : Fin m, w v) := by
  classical
  let rv : Fin m → Nat := fun v => Nat.ceil ((R : ℝ) * x v)
  let M : Nat := ∑ v : Fin m, rv v
  let F := GF s
  have hcardF : Fintype.card F = 2 ^ s := card_GF s hs
  let eF : F ≃ Fin (2 ^ s) := Fintype.equivFinOfCardEq hcardF
  let Coord := Sigma (fun v : Fin m => Fin (rv v))
  have hcardCoord : Fintype.card Coord = M := by
    dsimp [Coord, M]
    rw [Fintype.card_sigma]
    apply Finset.sum_congr rfl
    intro v hv
    simp
  let eCoord : Coord ≃ Fin M := Fintype.equivFinOfCardEq hcardCoord
  let αM : Fin M → F := fun i =>
    eF.symm ⟨i.val, Nat.lt_of_lt_of_le i.isLt hfield⟩
  have hαM : Function.Injective αM := by
    intro i1 i2 h
    have h1 := eF.symm.injective h
    have hval : i1.val = i2.val :=
      congrArg (fun z : Fin (2 ^ s) => z.val) h1
    exact Fin.ext hval
  -- state equivalence: Fin(2^t) ≃ (Fin R → F) × Fin(2^r)
  have hcardState : Fintype.card ((Fin R → F) × Fin (2 ^ r)) = 2 ^ t := by
    rw [Fintype.card_prod, Fintype.card_fun, Fintype.card_fin, hcardF, Fintype.card_fin]
    rw [← Nat.pow_mul, ← Nat.pow_add, htdef, Nat.mul_comm]
  let eState : ((Fin R → F) × Fin (2 ^ r)) ≃ Fin (2 ^ t) :=
    Fintype.equivFinOfCardEq hcardState
  let stateTo : Fin (2 ^ t) ≃ ((Fin R → F) × Fin (2 ^ r)) := eState.symm
  let yCoord : Fin (2 ^ t) → Coord → F := fun st c =>
    ∑ k : Fin R, (stateTo st).1 k * (αM (eCoord c)) ^ k.val
  let vecEquiv : (v : Fin m) → ((Fin (rv v) → F) × Fin (2 ^ r)) ≃
      Fin (2 ^ (s * rv v + r)) := fun v => by
    apply Fintype.equivFinOfCardEq
    rw [Fintype.card_prod, Fintype.card_fun, Fintype.card_fin, hcardF, Fintype.card_fin]
    rw [← Nat.pow_mul, ← Nat.pow_add, Nat.mul_comm]
  let f : ∀ v : Fin m, Fin (2 ^ t) → Fin (2 ^ (s * rv v + r)) :=
    fun v st => vecEquiv v (fun j : Fin (rv v) => yCoord st ⟨v, j⟩, (stateTo st).2)
  let q : Fin m → Nat := fun v => 2 ^ (s * rv v + r)
  have hcoord_eq : ∀ {st1 st2 : Fin (2 ^ t)} {e : Finset (Fin m)},
      (∀ v ∈ e, f v st1 = f v st2) →
      ∀ c ∈ e.sigma (fun v : Fin m => (Finset.univ : Finset (Fin (rv v)))),
        yCoord st1 c = yCoord st2 c ∧ (stateTo st1).2 = (stateTo st2).2 := by
    intro st1 st2 e heq c hc
    rcases c with ⟨v, j⟩
    simp only [Finset.mem_sigma, Finset.mem_univ, and_true] at hc
    have hvec := heq v hc
    have hpair := (vecEquiv v).injective hvec
    have hfirst := congrFun (congrArg Prod.fst hpair) j
    have hsecond := congrArg Prod.snd hpair
    exact ⟨hfirst, hsecond⟩
  -- The injectivity proof on each hyperedge uses polynomial uniqueness.
  have hfeas : HFeas H t q f := by
    intro e he st1 st2 hst
    have hlabels : ∀ v ∈ e, f v st1 = f v st2 := by
      intro v hv
      exact congrFun hst ⟨v, hv⟩
    -- choose R distinct coordinates inside e.sigma
    let Se : Finset Coord := e.sigma (fun v : Fin m => (Finset.univ : Finset (Fin (rv v))))
    have hCardSe : Se.card = ∑ v ∈ e, rv v := by
      dsimp [Se]
      rw [Finset.card_sigma]
      simp
    have hGeR : R ≤ Se.card := by
      rw [hCardSe]
      have hsumx : (∑ v ∈ e, x v) ≥ 1 := hxe e he
      have hge : (R : ℝ) ≤ ∑ v ∈ e, (rv v : ℝ) := by
        have hterm : ∀ v ∈ e, (R : ℝ) * x v ≤ (rv v : ℝ) := by
          intro v hv
          exact ceil_ge_of_real_bound (mul_nonneg (Nat.cast_nonneg R) (hx0 v))
        have hsum := Finset.sum_le_sum hterm
        have hRsum : (∑ v ∈ e, (R : ℝ) * x v) = (R : ℝ) * ∑ v ∈ e, x v := by
          rw [Finset.mul_sum]
        have hreq : (R : ℝ) * 1 ≤ (R : ℝ) * ∑ v ∈ e, x v :=
          mul_le_mul_of_nonneg_left hsumx (Nat.cast_nonneg R)
        have hcastsum : (∑ v ∈ e, (rv v : ℝ)) = ((∑ v ∈ e, rv v : Nat) : ℝ) := by
          push_cast; rfl
        rw [hcastsum]
        linarith
      exact_mod_cast hge
    obtain ⟨T, hTsub, hTcard⟩ := Finset.exists_subset_card_eq hGeR
    let eT : Fin R ≃ T := by
      refine (Fintype.equivFinOfCardEq ?_).symm
      rw [Fintype.card_coe]
      exact hTcard
    let rows : Fin R → Coord := fun j => (eT j).1
    have hrows : Function.Injective rows := by
      intro j k hjk
      have hsub : (eT j) = (eT k) := Subtype.ext hjk
      exact eT.injective hsub
    -- equality of code coordinates on all Se, hence on rows
    have hcoord : ∀ c ∈ T, yCoord st1 c = yCoord st2 c := by
      intro c hc
      exact (hcoord_eq hlabels c (hTsub hc)).1
    have hraw : (stateTo st1).2 = (stateTo st2).2 := by
      have hcardpos : 0 < T.card := by omega
      obtain ⟨c, hc⟩ := Finset.card_pos.mp hcardpos
      exact (hcoord_eq hlabels c (hTsub hc)).2
    have hmsg_eq : (stateTo st1).1 = (stateTo st2).1 := by
      let rowsM : Fin R → Fin M := fun j => eCoord (rows j)
      have hrowsM : Function.Injective rowsM := eCoord.injective.comp hrows
      apply mds_linear_injective αM hαM rowsM hrowsM
      funext j
      have h := hcoord (rows j) (eT j).2
      dsimp [yCoord, rowsM]
      exact h
    have hstate : stateTo st1 = stateTo st2 := Prod.ext hmsg_eq hraw
    exact stateTo.injective hstate
  refine ⟨q, f, hfeas, ?_⟩
  -- weighted cost bound
  have hqbits : ∀ v : Fin m, (ceilLog2 (q v) : ℝ) = (s : ℝ) * (rv v : ℝ) + (r : ℝ) := by
    intro v
    dsimp [q]
    rw [HypergraphCollapse.ceilLog2_two_pow]
    push_cast
    ring
  have hrv_le : ∀ v : Fin m, (rv v : ℝ) ≤ (R : ℝ) * x v + 1 := by
    intro v
    exact ceil_le_of_real_bound (mul_nonneg (Nat.cast_nonneg R) (hx0 v))
  have hW_nonneg : 0 ≤ ∑ v : Fin m, w v := Finset.sum_nonneg (fun v _ => hw v)
  have hsum_rv : (∑ v : Fin m, w v * (rv v : ℝ)) ≤
      (R : ℝ) * (∑ v : Fin m, w v * x v) + (∑ v : Fin m, w v) := by
    calc
      ∑ v : Fin m, w v * (rv v : ℝ)
          ≤ ∑ v : Fin m, w v * ((R : ℝ) * x v + 1) := by
            apply Finset.sum_le_sum
            intro v hv
            exact mul_le_mul_of_nonneg_left (hrv_le v) (hw v)
      _ = (R : ℝ) * (∑ v : Fin m, w v * x v) + (∑ v : Fin m, w v) := by
            have hsplit : (∑ v : Fin m, w v * ((R : ℝ) * x v + 1))
                = ∑ v : Fin m, ((R : ℝ) * (w v * x v) + w v) := by
              apply Finset.sum_congr rfl
              intro v hv
              ring
            rw [hsplit, Finset.sum_add_distrib, ← Finset.mul_sum]
  have hcost :
      WCost w t q = (s : ℝ) * (∑ v : Fin m, w v * (rv v : ℝ)) +
        (r : ℝ) * (∑ v : Fin m, w v) := by
    unfold WCost
    calc
      ∑ v : Fin m, w v * (ceilLog2 (q v) : ℝ)
          = ∑ v : Fin m, w v * ((s : ℝ) * (rv v : ℝ) + (r : ℝ)) := by
            apply Finset.sum_congr rfl
            intro v hv
            rw [hqbits v]
      _ = (s : ℝ) * (∑ v : Fin m, w v * (rv v : ℝ)) +
            (r : ℝ) * (∑ v : Fin m, w v) := by
            have hsplit : (∑ v : Fin m, w v * ((s : ℝ) * (rv v : ℝ) + (r : ℝ)))
                = ∑ v : Fin m, ((s : ℝ) * (w v * (rv v : ℝ)) + (r : ℝ) * w v) := by
              apply Finset.sum_congr rfl
              intro v hv
              ring
            rw [hsplit, Finset.sum_add_distrib, ← Finset.mul_sum, ← Finset.mul_sum]
  rw [hcost]
  have hs_nonneg : 0 ≤ (s : ℝ) := by positivity
  have hsb := mul_le_mul_of_nonneg_left hsum_rv hs_nonneg
  calc
    (s : ℝ) * (∑ v : Fin m, w v * (rv v : ℝ)) + (r : ℝ) * (∑ v : Fin m, w v)
        ≤ (s : ℝ) * ((R : ℝ) * (∑ v : Fin m, w v * x v) + (∑ v : Fin m, w v)) +
            (r : ℝ) * (∑ v : Fin m, w v) := by linarith
    _ = (R : ℝ) * (s : ℝ) * (∑ v : Fin m, w v * x v) +
          (s : ℝ) * (∑ v : Fin m, w v) + (r : ℝ) * (∑ v : Fin m, w v) := by ring
    _ ≤ (t : ℝ) * (∑ v : Fin m, w v * x v) +
          (s : ℝ) * (∑ v : Fin m, w v) + (r : ℝ) * (∑ v : Fin m, w v) := by
            have hsumx_nonneg : 0 ≤ ∑ v : Fin m, w v * x v :=
              Finset.sum_nonneg (fun v _ => mul_nonneg (hw v) (hx0 v))
            have htmul : (R : ℝ) * (s : ℝ) ≤ (t : ℝ) := by
              rw [htdef]; push_cast
              have hr0 : (0 : ℝ) ≤ (r : ℝ) := Nat.cast_nonneg r
              nlinarith
            have hmul := mul_le_mul_of_nonneg_right htmul hsumx_nonneg
            linarith

end

end HypergraphMDS
end NecessaryOrganizationMathlib

namespace NecessaryOrganizationMathlib
namespace HypergraphMDS

open NecessaryOrganization Partition Network HypergraphCollapse
open scoped BigOperators

private theorem exists_cover_lt_sInf {m : Nat} (H : HGraph m) (w : Fin m → ℝ)
    (hne : ∀ e ∈ H, e.Nonempty) {b : ℝ} (hb : tauF H w < b) :
    ∃ x : Fin m → ℝ, (∀ v, 0 ≤ x v) ∧
      (∀ e ∈ H, (1 : ℝ) ≤ ∑ v ∈ e, x v) ∧
      (∑ v : Fin m, w v * x v) < b := by
  classical
  have hne_set : (CoverCosts H w).Nonempty := cover_nonempty H w hne
  have hlt : sInf (CoverCosts H w) < b := by simpa [tauF] using hb
  obtain ⟨c, hc, hclt⟩ := exists_lt_of_csInf_lt hne_set hlt
  rcases hc with ⟨x, hx0, hxe, rfl⟩
  exact ⟨x, hx0, hxe, hclt⟩

/-- General finite common-source hypergraph collapse: for every finite hypergraph
with nonempty edges and every nonnegative weight vector, the weighted ceiling-bit
recovery cost satisfies `C_t^w/t → τ_f^w` as `t → ∞`, with explicit all-`t`
eventual upper construction and simultaneous lower bound. -/
theorem hypergraph_collapse_asymptotic {m : Nat} (H : HGraph m)
    (w : Fin m → ℝ) (hw : ∀ v, 0 ≤ w v)
    (hne : ∀ e ∈ H, e.Nonempty) :
    ∀ ε : ℝ, 0 < ε → ∃ T : Nat, 0 < T ∧ ∀ t : Nat, T ≤ t →
      ∃ q : Fin m → Nat, ∃ f : ∀ v : Fin m, Fin (2 ^ t) → Fin (q v),
        HFeas H t q f ∧
        (t : ℝ) * tauF H w ≤ WCost w t q ∧
        WCost w t q ≤ (t : ℝ) * (tauF H w + ε) := by
  intro ε hε
  have hε4 : 0 < ε / 4 := by linarith
  let W : ℝ := ∑ v : Fin m, w v
  have hW : 0 ≤ W := Finset.sum_nonneg (fun v _ => hw v)
  let R : Nat := Nat.ceil (4 * W / ε) + 1
  have hR : 0 < R := by dsimp [R]; omega
  have hRreal : 0 < (R : ℝ) := by exact_mod_cast hR
  have hWdiv : W / (R : ℝ) ≤ ε / 4 := by
    have hceil : 4 * W / ε ≤ (Nat.ceil (4 * W / ε) : ℝ) := Nat.le_ceil _
    have hRle : (Nat.ceil (4 * W / ε) : ℝ) ≤ (R : ℝ) := by
      dsimp [R]; push_cast; linarith
    have h4 : 4 * W / ε ≤ (R : ℝ) := le_trans hceil hRle
    have h4' : 4 * W ≤ (R : ℝ) * ε := by
      have := mul_le_mul_of_nonneg_right h4 (le_of_lt hε)
      field_simp [ne_of_gt hε] at this
      linarith
    rw [div_le_iff₀ hRreal]
    nlinarith
  -- choose a cover within epsilon/2 of the fractional optimum
  have hcover_exists : ∃ x : Fin m → ℝ, (∀ v, 0 ≤ x v) ∧
      (∀ e ∈ H, (1 : ℝ) ≤ ∑ v ∈ e, x v) ∧
      (∑ v : Fin m, w v * x v) < tauF H w + ε / 2 := by
    apply exists_cover_lt_sInf H w hne
    linarith
  rcases hcover_exists with ⟨x, hx0, hxe, hxlt⟩
  let rv : Fin m → Nat := fun v => Nat.ceil ((R : ℝ) * x v)
  let M : Nat := ∑ v : Fin m, rv v
  let S : Nat := Nat.max M R
  let T : Nat := R * S
  have hSpos : 0 < S := by
    have hRS : R ≤ S := Nat.le_max_right M R
    exact lt_of_lt_of_le hR hRS
  have hTpos : 0 < T := Nat.mul_pos hR hSpos
  refine ⟨T, hTpos, ?_⟩
  intro t ht
  let s : Nat := t / R
  let r : Nat := t % R
  have htdef : t = R * s + r := by
    have h := Nat.div_add_mod t R
    dsimp [s, r]
    simpa [s, r] using h.symm
  have hrmod : r < R := Nat.mod_lt t hR
  have hsR : R ≤ s := by
    have hle : R * R ≤ t := by
      have hSR : R ≤ S := by dsimp [S]; exact Nat.le_max_right M R
      have hRS : R * R ≤ R * S := Nat.mul_le_mul_left R hSR
      exact le_trans hRS ht
    have := (Nat.le_div_iff_mul_le hR).mpr (by simpa [s, Nat.mul_comm] using hle)
    simpa [s] using this
  have hsM : M ≤ s := by
    have hMS : M ≤ S := by dsimp [S]; exact Nat.le_max_left M R
    have hRM : R * M ≤ t := by
      have hRS : R * M ≤ R * S := Nat.mul_le_mul_left R hMS
      exact le_trans hRS ht
    have hMR : M * R ≤ t := by
      rwa [Nat.mul_comm] at hRM
    have := (Nat.le_div_iff_mul_le hR).mpr (by simpa [s] using hMR)
    simpa [s] using this
  have hspos : 0 < s := lt_of_lt_of_le hR hsR
  have hfield : M ≤ 2 ^ s := by
    calc M ≤ 2 ^ M := pow_two_ge_self M
      _ ≤ 2 ^ s := Nat.pow_le_pow_right (by decide) hsM
  obtain ⟨q, f, hfeas, hcost⟩ := mds_block_construction H w hw hne x hx0 hxe R s r hR hspos rfl hfield t htdef hrmod
  have htpos : 0 < t := lt_of_lt_of_le hTpos ht
  have htposR : (0 : ℝ) < (t : ℝ) := by exact_mod_cast htpos
  refine ⟨q, f, hfeas, ?_, ?_⟩
  · exact hypergraph_lower_bound H w hw hne htpos q f hfeas
  · -- weighted ceiling-bit upper bound divided by t
    have hs_le : (s : ℝ) ≤ (t : ℝ) / (R : ℝ) := by
      have hle : R * s ≤ t := by omega
      have hle' : ((R * s : Nat) : ℝ) ≤ (t : ℝ) := by exact_mod_cast hle
      push_cast at hle'; rw [le_div_iff₀ hRreal]; nlinarith
    have hs_over : (s : ℝ) / (t : ℝ) ≤ 1 / (R : ℝ) := by
      rw [div_le_div_iff₀ htposR hRreal]
      have hle : (s : ℝ) * (R : ℝ) ≤ (t : ℝ) := by
        have : R * s ≤ t := by omega
        have hc : ((R * s : Nat) : ℝ) ≤ (t : ℝ) := by exact_mod_cast this
        push_cast at hc; nlinarith
      nlinarith
    have hr_le : (r : ℝ) / (t : ℝ) ≤ 1 / (R : ℝ) := by
      rw [div_le_div_iff₀ htposR hRreal]
      have hrR : r < R := hrmod
      have hSM : R * R ≤ t := by
        have hSR : R ≤ S := by dsimp [S]; exact Nat.le_max_right M R
        have hRS : R * R ≤ R * S := Nat.mul_le_mul_left R hSR
        exact le_trans hRS ht
      have hnat : r * R ≤ t := by
        have h1 : r * R ≤ (R - 1) * R := Nat.mul_le_mul_right R (Nat.le_sub_one_of_lt hrR)
        have h2 : (R - 1) * R ≤ R * R := by
          have hpos : 0 < R := hR
          nlinarith [Nat.sub_add_cancel (Nat.succ_le_of_lt hpos)]
        exact le_trans (le_trans h1 h2) hSM
      have hreal : ((r * R : Nat) : ℝ) ≤ (t : ℝ) := by exact_mod_cast hnat
      push_cast at hreal
      nlinarith
    have hdivcost : WCost w t q / (t : ℝ) ≤
        (∑ v : Fin m, w v * x v) + (s : ℝ) / (t : ℝ) * W + (r : ℝ) / (t : ℝ) * W := by
      have h1 : WCost w t q ≤ (t : ℝ) * (∑ v : Fin m, w v * x v) +
          (s : ℝ) * W + (r : ℝ) * W := by
        simpa [W] using hcost
      rw [div_le_iff₀ htposR]
      have hmul : (t : ℝ) * ((∑ v : Fin m, w v * x v) +
          (s : ℝ) / (t : ℝ) * W + (r : ℝ) / (t : ℝ) * W) =
          (t : ℝ) * (∑ v : Fin m, w v * x v) + (s : ℝ) * W + (r : ℝ) * W := by
        field_simp [ne_of_gt htposR]
      rw [mul_comm]
      rw [hmul]
      exact h1
    have hdivbound : WCost w t q / (t : ℝ) ≤
        (∑ v : Fin m, w v * x v) + W / (R : ℝ) + W / (R : ℝ) := by
      have hsW : (s : ℝ) / (t : ℝ) * W ≤ (1 / (R : ℝ)) * W :=
        mul_le_mul_of_nonneg_right hs_over hW
      have hrW : (r : ℝ) / (t : ℝ) * W ≤ (1 / (R : ℝ)) * W :=
        mul_le_mul_of_nonneg_right hr_le hW
      calc
        WCost w t q / (t : ℝ)
            ≤ (∑ v : Fin m, w v * x v) + (s : ℝ) / (t : ℝ) * W + (r : ℝ) / (t : ℝ) * W := hdivcost
        _ ≤ (∑ v : Fin m, w v * x v) + (1 / (R : ℝ)) * W + (1 / (R : ℝ)) * W := by linarith
        _ = (∑ v : Fin m, w v * x v) + W / (R : ℝ) + W / (R : ℝ) := by
          field_simp [ne_of_gt hRreal]
    have htot : WCost w t q / (t : ℝ) ≤ tauF H w + ε := by
      have hxle : (∑ v : Fin m, w v * x v) + W / (R : ℝ) + W / (R : ℝ) ≤
          tauF H w + ε := by
        have h2 : W / (R : ℝ) + W / (R : ℝ) ≤ ε / 2 := by linarith
        linarith
      exact le_trans hdivbound hxle
    have hfinal := (div_le_iff₀ htposR).mp htot
    simpa [mul_comm, mul_left_comm, mul_assoc] using hfinal

end HypergraphMDS
end NecessaryOrganizationMathlib
