import NecessaryOrganization.Rule150

/-!
# NecessaryOrganization.Layout

Monomial layout-radius core (`R_circ(S^a)=gcd(a,n)` for nonzero shifts), the
layout-wise defect bound and its sharpness for `4 | n`, the explicit `n = 8`
endpoint certificate, and explicit open-status markers for the all-`n`
decimation classification and the general/non-monomial `R_tw`, `R_circ`
maxima.  No unverified `2|V|-3 alpha` bound is used anywhere.
-/

namespace NecessaryOrganization
namespace Layout

open Rule150

/-- Monomial circular layout radius core. -/
def RcircMonomial (n a : Nat) : Nat := monomialRadius n a

private theorem gcd_le_half_of_dvd_lt {n d : Nat} (hn : 0 < n)
    (hdvd : d ∣ n) (hpos : 0 < d) (hlt : d < n) : d ≤ n / 2 := by
  rcases hdvd with ⟨q, hq⟩
  have hqpos : 0 < q := by
    cases q with
    | zero => simp at hq; omega
    | succ q' => omega
  have hq1 : 1 < q := by
    cases q with
    | zero => omega
    | succ q' =>
      cases q' with
      | zero => simp at hq; omega
      | succ q'' => omega
  have hmul : d * 2 ≤ d * q := Nat.mul_le_mul_left d (by omega)
  have hmul' : d * 2 ≤ n := by rw [hq]; exact hmul
  exact (Nat.le_div_iff_mul_le (by decide : 0 < 2)).mpr hmul'

theorem Rcirc_defect_le (n a b : Nat) (hn : 0 < n)
    (ha : a % n ≠ 0) (hb : b % n ≠ 0) (hab : (a + b) % n ≠ 0) :
    RcircMonomial n (a + b) ≤
      RcircMonomial n a + RcircMonomial n b + n / 2 - 2 := by
  have hposa : 0 < a % n := by omega
  have hposb : 0 < b % n := by omega
  have hposab : 0 < (a + b) % n := by omega
  have hga : 0 < Nat.gcd (a % n) n := Nat.gcd_pos_of_pos_right _ hn
  have hgb : 0 < Nat.gcd (b % n) n := Nat.gcd_pos_of_pos_right _ hn
  have hgk : 0 < Nat.gcd ((a + b) % n) n := Nat.gcd_pos_of_pos_right _ hn
  have hkle : Nat.gcd ((a + b) % n) n ≤ (a + b) % n :=
    Nat.gcd_le_left n hposab
  have hkltmod : (a + b) % n < n := Nat.mod_lt _ hn
  have hklt : Nat.gcd ((a + b) % n) n < n := by omega
  have hkdvd : Nat.gcd ((a + b) % n) n ∣ n :=
    Nat.gcd_dvd_right _ _
  have hkhalf := gcd_le_half_of_dvd_lt hn hkdvd hgk hklt
  have h2 : 2 ≤ Nat.gcd (a % n) n + Nat.gcd (b % n) n := by omega
  unfold RcircMonomial monomialRadius
  rw [if_neg ha, if_neg hb, if_neg hab]
  omega

private theorem gcd_two_k_minus_one (k : Nat) (hk : 1 ≤ k) :
    Nat.gcd (2 * k - 1) (4 * k) = 1 := by
  let d := Nat.gcd (2 * k - 1) (4 * k)
  have hdvd1 : d ∣ 2 * k - 1 := Nat.gcd_dvd_left _ _
  have hdvd2 : d ∣ 4 * k := Nat.gcd_dvd_right _ _
  have hdvd2a : d ∣ 2 * (2 * k - 1) := by
    rcases hdvd1 with ⟨q, hq⟩
    refine ⟨2 * q, ?_⟩
    rw [hq]
    simp [Nat.mul_left_comm, Nat.mul_assoc, Nat.mul_comm]
  have hsub : 4 * k - 2 * (2 * k - 1) = 2 := by omega
  have hdvd_num : d ∣ 2 := by
    have h := Nat.dvd_sub hdvd2 hdvd2a
    rwa [hsub] at h
  have hdpos : 0 < d := Nat.gcd_pos_of_pos_right _ (by omega : 0 < 4 * k)
  have hdle : d ≤ 2 := by
    rcases hdvd_num with ⟨q, hq⟩
    have hqpos : 0 < q := by
      cases q with
      | zero => simp at hq
      | succ q' => omega
    have hmul : d * 1 ≤ d * q := Nat.mul_le_mul_left d hqpos
    rw [Nat.mul_one] at hmul
    rw [← hq] at hmul
    exact hmul
  by_cases hd1 : d = 1
  · exact hd1
  · have hd2 : d = 2 := by omega
    have hdvdodd : 2 ∣ 2 * k - 1 := by
      have := hdvd1
      rwa [hd2] at this
    rcases hdvdodd with ⟨r, hr⟩
    omega

theorem Rcirc_defect_sharp_4_dvd_n (k : Nat) (hk : 1 ≤ k) :
    RcircMonomial (4 * k) (2 * k) - RcircMonomial (4 * k) 1 -
      RcircMonomial (4 * k) (2 * k - 1) = (4 * k) / 2 - 2 := by
  have hkpos : 0 < k := by omega
  have hmod1 : (2 * k) % (4 * k) = 2 * k :=
    Nat.mod_eq_of_lt (by omega)
  have hmod2 : 1 % (4 * k) = 1 :=
    Nat.mod_eq_of_lt (by omega)
  have hmod3 : (2 * k - 1) % (4 * k) = 2 * k - 1 :=
    Nat.mod_eq_of_lt (by omega)
  unfold RcircMonomial monomialRadius
  rw [hmod1, hmod2, hmod3]
  rw [if_neg (by omega : ¬ 2 * k = 0),
      if_neg (by omega : ¬ (1 : Nat) = 0),
      if_neg (by omega : ¬ 2 * k - 1 = 0)]
  have hg1 : Nat.gcd (2 * k) (4 * k) = 2 * k := by
    apply Nat.gcd_eq_left
    refine ⟨2, ?_⟩
    simp [Nat.mul_left_comm, Nat.mul_assoc, Nat.mul_comm]
  have hg2 : Nat.gcd 1 (4 * k) = 1 := Nat.gcd_one_left _
  have hg3 : Nat.gcd (2 * k - 1) (4 * k) = 1 := gcd_two_k_minus_one k hk
  rw [hg1, hg2, hg3]
  omega

/-- Explicit endpoint certificate at `n = 8`: `S * S^3 = S^4` gives the
layout defect `4 - 1 - 1 = 2 = 8/2 - 2`. -/
theorem endpoint_n8_certificate :
    RcircMonomial 8 1 = 1 ∧ RcircMonomial 8 3 = 1 ∧
      RcircMonomial 8 4 = 4 ∧
      RcircMonomial 8 4 - RcircMonomial 8 1 - RcircMonomial 8 3 = 8 / 2 - 2 := by
  decide

/-! ## Explicit open-status markers for unresolved all-`n` claims -/

inductive TheoremStatus where
  | proved
  | open
  deriving DecidableEq

inductive OpenItem where
  | allN_Dn_classification
  | nonMonomial_Rtw_maximum
  | general_Rcirc_maximum
  deriving DecidableEq

def openItemStatus : OpenItem → TheoremStatus := fun _ => .open

/-- Template statement for an exact all-`n` `R_circ` maximum formula. -/
def Rcirc_maximumStatement (M : Nat → Nat) : Prop :=
  ∀ n : Nat, 1 < n →
    (∀ p : R n, R_circ n p ≤ M n) ∧
    (∃ p : R n, R_circ n p = M n)

/-- Non-monomial masks (support size at least two). -/
def isMonomial {n : Nat} (p : R n) : Bool :=
  decide ((supportList p).length ≤ 1)

/-- Template statement for the exact non-monomial `R_tw` maximum formula. -/
def Rtw_nonomialMaximumStatement (M : Nat → Nat) : Prop :=
  ∀ n : Nat, 1 < n →
    (∀ p : R n, isMonomial p = false → R_tw n p ≤ M n) ∧
    (∃ p : R n, isMonomial p = false ∧ R_tw n p = M n)

theorem allN_Dn_classificationStatus :
    openItemStatus OpenItem.allN_Dn_classification = .open := rfl

theorem nonMonomial_Rtw_maximumStatus :
    openItemStatus OpenItem.nonMonomial_Rtw_maximum = .open := rfl

theorem general_Rcirc_maximumStatus :
    openItemStatus OpenItem.general_Rcirc_maximum = .open := rfl

end Layout
end NecessaryOrganization
